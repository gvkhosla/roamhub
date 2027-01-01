# How it looks and sounds

**Calm and sharp.** One question in the middle, a picture that answers it, and much room. The page should feel like a relative of [pi.dev](https://pi.dev), and never pass for it.

## The islands

They are the picture everybody remembers. An island is a kind, a block is a plugin, and its height is the project's stars, shared among its plugins. A search flattens what does not match and raises what does. At night the windows are lit. `site/island.js` draws them everywhere, at whole-number sizes, and nothing is drawn while nothing moves.

## The mark

Ten squares that form a plug. In the bar on top they slide into a skyline and back, twice. Everywhere else they stand still. `tools/mark.py` writes it to all its places. It never shows Pi's logo, not even for a moment.

## Type and colour

- Niphra Serif for headings, Niphra Sans for text, Niphra Mono for commands only.
- Paper `#fcfcfc`, night `#1c1c1c`, and coral for the one thing that matters. One red button on a page.
- The seven colours belong to the islands.
- Use the names at the top of `site/style.css` (`--ink`, `--soft`, `--line`, `--fill`, `--r`). Do not invent new ones.

## Words

- Short, plain words that somebody who does not program understands.
- No dashes as punctuation, no hype, no labels that need a second sentence.
- No zeros and no empty boxes: what has nothing to say is not there.
- The name is RoamHub. Call it a community page. Earendil's [trademark policy](https://earendil.com/posts/pi-trademark-policy) keeps words like "official", "store" and "marketplace" for itself, and asks for the notice at the foot of every page.

## Before you send a change

- 320, 402, 768, 1024, 1440 and 2560 wide, light and dark.
- By touch, by mouse, by keyboard, and with reduced motion.
- Nothing jumps while it loads, and nothing is cut off. On a phone, whatever you press is at least 44 pixels tall.
- A plugin opens in a window on top of where the reader is. The page behind it must not move, also after going back.
