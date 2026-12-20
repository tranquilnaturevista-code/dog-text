# The Funniest Text Your Dog Would Send You

[![The Funniest Text Your Dog Would Send You](https://make.fun/badge/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7.svg)](https://make.fun/bounty/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7)
[![Rank](https://make.fun/badge/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7/tranquilnaturevista-code/dog-text/rank.svg)](https://make.fun/bounty/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7)
[![Reward](https://make.fun/badge/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7/tranquilnaturevista-code/dog-text/reward.svg)](https://make.fun/bounty/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7)

Entry for the [make.fun bounty "The Funniest Text Your Dog Would Send You"](https://make.fun/bounty/u-vinzsenzo-the-funniest-text-your-dog-would-send-you-e0ef6ba7) ($2, 5 paid places).

The entry is one text message a dog would send its owner, at most
160 characters. The neighbour got a dog twice its size, it barked
anyway, and its farewell words go not to the owner but to the tennis
ball lost under the couch — brave, loyal, and with a dog's true
priorities.

`main.py` writes that line, exactly as written, to
`/output/entry.txt`. It needs no network and nothing varies between
runs, so the judged text is always the same text.

## How it works

Run `python3 main.py` and the script writes the entry text to the
output folder (the `MAKEFUN_OUTPUT_DIR` environment variable, or
`OUTPUT_DIR`, or `/output` when neither is set), creating the folder
if it does not exist yet.

## Verification

After writing, the script checks that the text is between 1 and 160
characters (counted as Unicode code points), is a single line, and is
not only whitespace. Running it twice produces byte-identical output.
