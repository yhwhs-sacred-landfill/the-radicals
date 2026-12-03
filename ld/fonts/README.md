# Han type

`RadicalsHan.otf` is a renamed subset of Noto Serif CJK TC Regular from
We The Nameless. Its upstream copyright and SIL Open Font License are
retained. [Noto CJK](https://github.com/notofonts/noto-cjk) · [OFL](OFL.txt)

`RadicalsHanSupplement.ttf` is a renamed subset of BabelStone Han 16.0.3.
It supplies the 31 forms outside the primary face. Its original credits
and Arphic Public License are retained. The modified file includes a
dated notice in its font metadata.
[BabelStone Han](https://www.babelstone.co.uk/Fonts/Han.html) · [Arphic Public License](ARPHICPL.TXT)

After `make build/shapes.tex`, use Python with FontTools to regenerate the
subsets from their upstream fonts.

```sh
python3 ld/subset_fonts.py /path/to/NotoSerifCJKtc-Regular.otf /path/to/BabelStoneHan.ttf
```
