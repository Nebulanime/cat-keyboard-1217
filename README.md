# Deny Everything: The Cat on the Keyboard

[![make.fun bounty](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Nebulanime/cat-keyboard-1217/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/Nebulanime/cat-keyboard-1217/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

A plump orange tabby has accidentally sent a wall of gibberish to everyone, and
now sits on the keyboard in wide-eyed, entirely unconvincing denial. The monitor
glows cyan with the evidence (`asdfghjkl;;;;`, `qwertyuiop`, `zzzzzzzz`) under a
red **SENT TO: EVERYONE** banner while a cream `ESC` keycap clings to the cat's
forehead.

## Scene

- Teal-navy night wall with a moonlit window in the top-left, warm wood desk below.
- Big monitor top-right: dark bezel, glowing cyan screen, red sent-banner pill.
- Huge round-headed orange tabby, cream belly and stripes, enormous green eyes
  glancing left, one ear flattened, rosy cheeks, tiny "o" mouth.
- One paw planted on the foreground keys (pink pads), the other raised beside the
  face as a denial gesture (pads to viewer).
- Full-width slate keyboard with cream QWERTY/ASDF keys, a spacebar, a few
  depressed/missing keys and 2-3 keycaps flying loose; top-lit body gradient
  and a darker front lip give it real desk-level depth.
- Text is limited to screen gibberish, the banner, `ESC`, and key letters.
- Cyan screen light spills onto the desk and keyboard, while a cool window
  rim-light traces the cat's edge and a guilty bead of sweat sits at its temple.

## Usage

Requires Pillow only.

```bash
pip install pillow
python3 main.py
```

Renders deterministically at a 2048px supersampled canvas, downscaled with
LANCZOS to a 1024x1024 PNG at `/output/entry.png`. The script creates the output
directory if needed. No network access or random seeds are used.
