"""Flash a MicroPython program onto a micro:bit V2, with the MicroPython of our choice.

Usage:
    py microbit_flash.py my_program.py              (flash it onto the micro:bit, as main.py)
    py microbit_flash.py my_program.py song.py      (more files go on too, under their own names)
    py microbit_flash.py my_program.py some_folder  (write micropython.hex into the folder instead)
    py microbit_flash.py                            (flash MicroPython on its own, no program)

Why this exists: VS Code's micro:bit extension flashes with `uflash`, and uflash always puts the
MicroPython built into it on the board: a 2021 beta (v2.0.0-beta.5). Its option to use another
(-r) no longer works, and uflash isn't updated any more. This script does uflash's job with the
MicroPython file named in RUNTIME below. C:\\bin\\uflash.bat calls it, so the extension's "Build
current file to Micro:Bit" uses it without knowing.

How flashing works: a .hex file is a list of "put these bytes at this address" lines (Intel hex).
MicroPython's hex fills most of the flash. Our program goes into MicroPython's file system, a
small area of flash, as a file called main.py, which MicroPython runs when the board starts. So we
add the lines for the file system to MicroPython's hex and copy the result onto the MICROBIT drive;
the board flashes itself from it.

Did it work? Copying the hex is only half of it: then the board writes it into itself, and the
MICROBIT drive vanishes and comes back. If that goes wrong, the board shows a sad face and a number
(506: "file sent out of order"), and leaves FAIL.TXT on the drive saying why. So this script waits
for the drive to come back and looks for FAIL.TXT: "Flashed OK", or "Flash failed" with the reason
(and exit code 1, so VS Code shows it). It also waits for the drive to be ready before copying:
copying while it's still coming back from the last flash is how a 506 happens.

More files: the first file always goes on as main.py; any others (a song.py, a module to import) go on
under their own names, in the same file system.

Too big? The file system has about 20 KB, for all the files together. If they don't fit, the Python
files are flashed without their comments (the files on the PC keep them): every line stays where it was,
blank where a comment was, so the line numbers in error messages still match the file. They're also
indented with tabs instead of spaces (a tab is 1 byte, 4 spaces are 4; Python only needs indents to be
consistent). Still too big, and
their docstrings (the explanations in triple quotes at the top of functions) come out too, the same way:
their lines left blank. Strings that are part of the code (like a song.py's SONG = ...) are never touched.

Only for the micro:bit V2 (MicroPython for V2 hex files, not "universal" V1+V2 ones).
The main.py packing follows uflash (https://github.com/ntoll/uflash, MIT licence).
"""

import ast
import io
import os
import string
import struct
import sys
import time
import tokenize

# The MicroPython to use, kept next to this script. To change version, download the new hex from
# https://github.com/microbit-foundation/micropython-microbit-v2/releases and change this line.
RUNTIME = "micropython-microbit-v2.1.2.hex"

# The flash layout table that MicroPython's build puts in its hex (see addlayouttable.py in
# micropython-microbit-v2): 16-byte entries, the last one a header with two magic numbers, ending
# at the end of a 4 KB page.
LAYOUT_MAGIC1 = 0x597F30FE
LAYOUT_MAGIC2 = 0xC1B1D79D
REGION_FILE_SYSTEM = 3

CHUNK_SIZE = 128        # the file system stores files in 128-byte chunks...
CHUNK_DATA_SIZE = 126   # ...whose first and last bytes link to the previous and next chunk


def read_hex(lines):
    """Turn Intel hex lines into a dictionary {address: byte}, to look things up in."""
    memory = {}
    base = 0
    for line in lines:
        line = line.strip()
        if not line.startswith(":"):
            continue
        record = bytes.fromhex(line[1:])
        length, address, kind = record[0], (record[1] << 8) | record[2], record[3]
        data = record[4:4 + length]
        if kind == 0x00:                       # data
            for i, byte in enumerate(data):
                memory[base + address + i] = byte
        elif kind == 0x02:                     # extended segment address
            base = struct.unpack(">H", data)[0] << 4
        elif kind == 0x04:                     # extended linear address (the top 16 bits)
            base = struct.unpack(">H", data)[0] << 16
    return memory


def find_file_system(memory):
    """Read MicroPython's flash layout table: where its file system starts and ends."""
    def read(address, count):
        return bytes(memory.get(address + i, 0xFF) for i in range(count))

    for page_end in range(0x1000, 0x80001, 0x1000):
        magic1, version, table_length, regions, page_size_log2, magic2 = struct.unpack(
            "<IHHHHI", read(page_end - 16, 16))
        if magic1 == LAYOUT_MAGIC1 and magic2 == LAYOUT_MAGIC2:
            table_start = page_end - 16 - table_length
            for n in range(regions):
                region, _, page, length, _ = struct.unpack(
                    "<BBHI8s", read(table_start + 16 * n, 16))
                if region == REGION_FILE_SYSTEM:
                    start = page << page_size_log2
                    return start, start + length, 1 << page_size_log2
    raise ValueError("no flash layout table in the MicroPython hex: is it a V2 hex?")


class TooBig(ValueError):
    pass


def without_comments(script):
    """The program with its comments taken out (by Python's own tokenizer, so a # inside a string is left
    alone), and spaces at the ends of lines. Every line is kept, so line numbers still match."""
    text = script.decode("utf-8").replace("\r\n", "\n")
    tokens = [tok for tok in tokenize.generate_tokens(io.StringIO(text).readline) if tok.type != tokenize.COMMENT]
    text = tokenize.untokenize(tokens)
    return "\n".join(line.rstrip() for line in text.split("\n")).encode("utf-8")


def without_docstrings(script):
    """The program with its docstrings taken out too: each one's lines left blank, so line numbers still
    match. A docstring is a string that's a whole statement on its own: the first thing in a function, class or
    file. If it was all a function had, a pass takes its place (a function can't be empty)."""
    text = script.decode("utf-8").replace("\r\n", "\n")
    lines = text.split("\n")
    tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    skip = (tokenize.NL, tokenize.COMMENT)
    real = [tok for tok in tokens if tok.type not in skip]
    for n, tok in enumerate(real):
        if tok.type != tokenize.STRING or n + 1 >= len(real) or real[n + 1].type != tokenize.NEWLINE:
            continue
        if n and real[n - 1].type not in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT):
            continue                              # part of a longer statement, like x = "..."
        (row, col), (end_row, end_col) = tok.start, tok.end
        if lines[row - 1][:col].strip() or lines[end_row - 1][end_col:].strip():
            continue                              # shares a line with something else: leave it
        after = real[n + 2] if n + 2 < len(real) else None
        only = n and real[n - 1].type == tokenize.INDENT and (after is None or after.type in (tokenize.DEDENT, tokenize.ENDMARKER))
        indent = lines[row - 1][:col]             # the docstring's indent (spaces or tabs)
        for r in range(row - 1, end_row):
            lines[r] = ""
        if only:
            lines[row - 1] = indent + "pass"
    return "\n".join(lines).encode("utf-8")


def tabbed(how):
    """how(), then indented with tabs."""
    return lambda script: with_tabs(how(script).decode("utf-8")).encode("utf-8")


def with_tabs(text):
    """The program indented with a tab for each level instead of spaces (a tab is 1 byte; 4 spaces are 4).
    Python's own tokenizer finds each line's level, so it works whatever the indent was (4 spaces, 2...).
    Lines inside a string that runs over several lines are left alone: their spaces are part of the text.
    Every line stays where it was. Returns the text unchanged if the result isn't the same program."""
    lines = text.split("\n")
    depth = 0
    new_line = True
    level = {}           # line number -> its level, for the first line of each statement
    carried_on = {}      # line number -> its level, for the other lines of a statement (inside brackets)
    inside_string = set()
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.INDENT:
            depth += 1
        elif token.type == tokenize.DEDENT:
            depth -= 1
        elif token.type == tokenize.NEWLINE:
            new_line = True
        elif token.type not in (tokenize.NL, tokenize.COMMENT, tokenize.ENDMARKER):
            row = token.start[0]
            if token.type == tokenize.STRING and token.end[0] > row:
                inside_string.update(range(row + 1, token.end[0] + 1))
            if new_line:
                level[row] = depth
                new_line = False
            elif row not in level:
                carried_on.setdefault(row, depth + 1)
    for n in range(len(lines)):
        row = n + 1
        if row in inside_string or not lines[n].strip():
            continue
        if row in level:
            lines[n] = "\t" * level[row] + lines[n].lstrip(" \t")
        elif row in carried_on:
            lines[n] = "\t" * carried_on[row] + lines[n].lstrip(" \t")
    tabbed = "\n".join(lines)
    try:
        if ast.dump(ast.parse(tabbed)) == ast.dump(ast.parse(text)):
            return tabbed
    except SyntaxError:
        pass
    return text


def chunks_needed(name, script):
    """How many chunks a file takes: the first holds its header and the start, the rest 126 bytes each."""
    first_size = CHUNK_SIZE - (3 + len(name)) - 1
    return 1 + max(0, -(-(len(script) - first_size) // CHUNK_DATA_SIZE))


def pack_file(name, script, first_number):
    """Pack one file into file system chunks (as uflash does), numbered from first_number."""
    # The first chunk starts: 0xFE (a file starts here), where the file ends in its last chunk
    # (filled in below), the name's length, and the name.
    header = b"\xFE\xFF" + struct.pack("B", len(name)) + name
    first_size = CHUNK_SIZE - len(header) - 1
    chunk = header + script[:first_size]
    script = script[first_size:]
    chunks = [bytearray(chunk + b"\xFF" * (CHUNK_SIZE - len(chunk)))]
    while script:
        number = first_number + len(chunks)   # this chunk's number
        chunks[-1][-1] = number               # the previous chunk's last byte points to this one
        chunk = struct.pack("B", number - 1) + script[:CHUNK_DATA_SIZE]   # this one points back
        script = script[CHUNK_DATA_SIZE:]
        chunks.append(bytearray(chunk + b"\xFF" * (CHUNK_SIZE - len(chunk))))
    end_offset = (len(chunk) - 1) % CHUNK_DATA_SIZE
    chunks[0][1] = end_offset
    if end_offset == 0:                       # the file ends exactly at a chunk's end: uflash
        number = first_number + len(chunks)   # adds an empty chunk after it
        chunks[-1][-1] = number
        chunks.append(bytearray(struct.pack("B", number - 1) + b"\xFF" * (CHUNK_SIZE - 1)))
    return chunks


def pack_files(files, space):
    """Pack the files [(name, contents), ...] into file system chunks, one after another. Chunks are
    numbered from 1 across all the files."""
    # Windows line endings become \n in Python files only: any other file (a song.bin) goes on byte for byte,
    # because in a binary file a 13 is just a number, not a line ending.
    files = [(name.encode("utf-8"), script.replace(b"\r\n", b"\n").replace(b"\r", b"\n") if name.endswith(".py")
              else script) for name, script in files]
    # Too big for the space? Say so before numbering the chunks: a chunk's number is one byte, so past 255
    # chunks (about 32 KB) they can't even be numbered.
    needed = sum(chunks_needed(name, script) for name, script in files) * CHUNK_SIZE
    if needed > space:
        raise TooBig("too big for the file system ({} bytes of chunks, {} free)".format(needed, space))
    chunks = []
    for name, script in files:
        chunks += pack_file(name, script, len(chunks) + 1)
    data = b"".join(bytes(c) for c in chunks)
    if len(data) > space:
        raise TooBig("too big for the file system ({} bytes of chunks, {} free)".format(len(data), space))
    return data


def hex_records(address, data):
    """Intel hex lines putting data at address, 16 bytes a line.

    Each data line holds only the bottom 16 bits of its address; an "extended linear address" line
    sets the top 16 bits for the lines after it. So one goes first, and another each time the data
    crosses into the next 64 KB block (the file system crosses one at 0x70000).
    """
    def record(kind, address16, payload):
        raw = struct.pack(">BHB", len(payload), address16, kind) + payload
        return ":" + raw.hex().upper() + "{:02X}".format(-sum(raw) & 0xFF)

    lines = []
    top = None
    for i in range(0, len(data), 16):
        here = address + i
        if here >> 16 != top:
            top = here >> 16
            lines.append(record(0x04, 0, struct.pack(">H", top)))
        lines.append(record(0x00, here & 0xFFFF, data[i:i + 16]))
    return lines


def build_hex(runtime_lines, files):
    """MicroPython's hex with the files [(name, contents), ...] added in its file system."""
    lines = [line.strip() for line in runtime_lines if line.strip()]
    if not files:
        return "\n".join(lines) + "\n"
    fs_start, fs_end, page_size = find_file_system(read_hex(lines))
    # The file system's last page is MicroPython's scratch page, marked with one 0xFD byte.
    scratch = fs_end - page_size
    data = pack_files(files, scratch - fs_start)
    added = hex_records(fs_start, data) + hex_records(scratch, b"\xFD")
    # Put the new lines before the last two (the start address and the end-of-file line), as
    # MicroPython's own build does with its layout table.
    return "\n".join(lines[:-2] + added + lines[-2:]) + "\n"


def find_microbit():
    """The drive letter of the micro:bit (the drive called MICROBIT), or None."""
    import ctypes
    for letter in string.ascii_uppercase:
        root = letter + ":\\"
        if not os.path.exists(root):
            continue
        name = ctypes.create_unicode_buffer(261)
        if ctypes.windll.kernel32.GetVolumeInformationW(root, name, 261, None, None, None, None, 0):
            if name.value == "MICROBIT":
                return root
    return None


def wait_for(ready, seconds):
    """Check ready() every tenth of a second until it's true, for up to `seconds`. True if it came true."""
    end = time.time() + seconds
    while time.time() < end:
        if ready():
            return True
        time.sleep(0.1)
    return ready()


def drive_ready():
    """The micro:bit's drive letter if its drive is there and readable (DETAILS.TXT can be seen), or None."""
    root = find_microbit()
    if root and os.path.exists(os.path.join(root, "DETAILS.TXT")):
        return root
    return None


def check_flash(root):
    """After copying: wait for the board to flash itself (its drive vanishes and comes back), then look for
    FAIL.TXT. Gives back the reason it failed, or None if it worked. Sometimes the drive comes back too quickly to
    be seen going (it happened straight after a failed flash): then it's not called a failure, FAIL.TXT is still
    looked for, and it says it couldn't see the restart."""
    went = wait_for(lambda: not drive_ready(), 15)
    if not wait_for(drive_ready, 30):
        return "the MICROBIT drive didn't come back. Unplug it, plug it back in, and try again."
    time.sleep(1)
    root = drive_ready()
    fail = os.path.join(root, "FAIL.TXT")
    if os.path.exists(fail):
        with open(fail, errors="replace") as f:
            return " ".join(f.read().split()) + " (from FAIL.TXT on the MICROBIT drive)"
    if not went:
        print("(Couldn't see the micro:bit restart, but it left no FAIL.TXT.)")
    return None


def copy_hex(target, hex_text):
    """Copy the hex to the MICROBIT drive. Now and then Windows fails partway ([Errno 22] Invalid argument), and
    the board, given half a program, shows 506 ("file sent out of order"). A whole copy puts that right, so then
    wait for the drive and copy it once more."""
    for attempt in range(2):
        try:
            with open(target, "w", newline="\n") as f:
                f.write(hex_text)
                f.flush()
                os.fsync(f.fileno())     # make sure it's all gone to the board before waiting for it
            return
        except OSError as e:
            if attempt:
                raise
            print("Copying failed ({}): waiting for the micro:bit, then copying it again.".format(e))
            wait_for(lambda: not drive_ready(), 10)
            if not wait_for(drive_ready, 30):
                raise IOError("the MICROBIT drive didn't come back. Unplug it, plug it back in, and try again.")


def main(args):
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, RUNTIME)) as f:
        runtime_lines = f.readlines()
    # A last argument that's a folder: write the hex there instead of flashing.
    folder = None
    if args and os.path.isdir(args[-1]):
        folder = args[-1]
        args = args[:-1]
    # The files: the first goes on as main.py, any others under their own names.
    files = []
    for n, path in enumerate(args):
        if n == 0 and not path.endswith(".py"):
            raise ValueError("Python files must end in .py: " + path)
        with open(path, "rb") as f:
            name = "main.py" if n == 0 else os.path.basename(path)
            if any(name == other for other, _ in files):
                raise ValueError("two files would both be called " + name)
            files.append((name, f.read()))

    def strip(how):
        """The files, with how() applied to the Python ones."""
        return [(name, how(script) if name.endswith(".py") else script) for name, script in files]

    try:
        hex_text = build_hex(runtime_lines, files)
    except TooBig as e:
        print("Too big with comments ({}), so flashing without them, indented with tabs. Line numbers still "
              "match.".format(e))
        files = strip(tabbed(without_comments))
        try:
            hex_text = build_hex(runtime_lines, files)
        except TooBig as e:
            print("Still too big ({}), so without docstrings too. Line numbers still match.".format(e))
            files = strip(tabbed(without_docstrings))
            hex_text = build_hex(runtime_lines, files)
    to_board = folder is None
    if to_board:
        # Wait for the drive to be ready: it may still be coming back from the last flash.
        if not wait_for(drive_ready, 15):
            raise IOError("Unable to find micro:bit. Is it plugged in?")
        folder = drive_ready()
    target = os.path.join(folder, "micropython.hex")
    what = " + ".join(os.path.basename(path) for path in args) if args else "MicroPython on its own"
    print("Flashing {} with {} to: {}".format(what, RUNTIME, target))
    if to_board:
        copy_hex(target, hex_text)
    else:
        with open(target, "w", newline="\n") as f:
            f.write(hex_text)
    if to_board:
        problem = check_flash(folder)
        if problem:
            print("Flash failed: " + problem)
            sys.exit(1)
        print("Flashed OK")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as e:
        print("microbit_flash: " + str(e))
        sys.exit(1)
