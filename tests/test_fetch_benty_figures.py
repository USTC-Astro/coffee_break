import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import fetch_benty


class SourceFigureTests(unittest.TestCase):
    def test_inline_nature_figure_is_included_in_summary(self):
        with tempfile.TemporaryDirectory() as temp:
            output_dir = Path(temp)

            def make_source(_arxiv_id, directory):
                source = Path(directory)
                (source / "fig").mkdir(parents=True)
                (source / "main.tex").write_text(
                    r"""\documentclass{nature}
\title{Vertical breathing in the Milky Way}
\begin{document}
\begin{abstract}The bar region breathes.\end{abstract}
\clearpage
\noindent\includegraphics[width=\textwidth]{fig/Fig_1_longitude.png}
\noindent\textbf{Fig.~1 $|$ Breathing proper motion along Galactic longitude.} Points are Gaia values.
\clearpage
""",
                    encoding="utf-8",
                )
                (source / "fig" / "Fig_1_longitude.png").write_bytes(b"image")

            with patch.object(fetch_benty, "_download_source", side_effect=make_source):
                summary = fetch_benty._simple_source_summary("2611.36839", 2, output_dir)

            text = summary.read_text(encoding="utf-8")
            self.assertIn('src="/data/figs/2611.36839/Fig_1_longitude.png"', text)
            self.assertIn("Breathing proper motion along Galactic longitude.", text)
            self.assertIn("Points are Gaia values.", text)

    def test_overpic_figure_is_included_in_summary(self):
        with tempfile.TemporaryDirectory() as temp:
            output_dir = Path(temp)

            def make_source(_arxiv_id, directory):
                source = Path(directory)
                source.mkdir(parents=True)
                (source / "main.tex").write_text(
                    r"""\documentclass{aastex701}
\title{A supernova with a second peak}
\begin{document}
\begin{abstract}A light curve with a post-maximum bump.\end{abstract}
\begin{figure}[htbp]
\begin{overpic}[width=0.44\textwidth]{light_curve.png}
\end{overpic}
\caption{The light curve reveals a second peak.}
\label{fig:light_curve}
\end{figure}
""",
                    encoding="utf-8",
                )
                (source / "light_curve.png").write_bytes(b"image")

            with patch.object(fetch_benty, "_download_source", side_effect=make_source):
                summary = fetch_benty._simple_source_summary("2611.24204", 2, output_dir)

            text = summary.read_text(encoding="utf-8")
            self.assertIn('src="/data/figs/2611.24204/light_curve.png"', text)
            self.assertIn("The light curve reveals a second peak.", text)
            self.assertTrue((output_dir / "figs" / "2611.24204" / "light_curve.png").exists())


if __name__ == "__main__":
    unittest.main()
