% Clean, pdflatex & Overleaf-ready class for 2-3 page CS PhD Fellowship Proposals
% (Google PhD Fellowship, NVIDIA, Apple Scholars, Meta, Microsoft Research, Jane Street).
% Inspired by Fumeng-Yang/template-research-statement-2024 & Shan Chen's 2024 Google Fellowship layout,
% using zero external font files so it compiles cleanly anywhere.

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{fellowship}[2026/12/27 CS Systems & Security PhD Fellowship Class]

\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[11pt,letterpaper]{article}

\RequirePackage[T1]{fontenc}
\RequirePackage[utf8]{inputenc}
\RequirePackage{newtxtext,newtxmath} % Clean Times-like font compatible with pdflatex & Overleaf
\RequirePackage[scaled=0.92]{helvet}
\RequirePackage{microtype}
\RequirePackage[letterpaper,top=0.85in,bottom=0.85in,left=0.85in,right=0.85in,footskip=0.35in]{geometry}
\RequirePackage{xcolor}
\RequirePackage{graphicx}
\RequirePackage{booktabs}
\RequirePackage{enumitem}
\RequirePackage{titlesec}
\RequirePackage{fancyhdr}
\RequirePackage{lastpage}
\RequirePackage[numbers,sort&compress]{natbib}
\RequirePackage[colorlinks=true,linkcolor=accent,citecolor=accent,urlcolor=accent]{hyperref}

\definecolor{accent}{HTML}{1B5E9A}
\definecolor{muted}{HTML}{5A6470}
\definecolor{calloutbg}{HTML}{F4F7FA}
\definecolor{awardred}{HTML}{C62828}

% Compact, scannable section typography
\titleformat{\section}{\sffamily\bfseries\large\color{accent}}{\thesection}{0.6em}{}[\vspace{2pt}\titlerule]
\titlespacing{\section}{0pt}{10pt plus 2pt minus 2pt}{5pt plus 1pt}

\titleformat{\subsection}{\sffamily\bfseries\normalsize\color{black}}{\thesubsection}{0.5em}{}
\titlespacing{\subsection}{0pt}{7pt plus 2pt minus 1pt}{3pt plus 1pt}

\titleformat{\subsubsection}{\sffamily\bfseries\small\color{muted}}{\thesubsubsection}{0.5em}{}
\titlespacing{\subsubsection}{0pt}{5pt plus 1pt minus 1pt}{2pt}

\titleformat{\paragraph}[runin]{\bfseries}{}{0em}{}[.\hspace{0.4em}]
\titlespacing{\paragraph}{0pt}{4pt plus 1pt minus 1pt}{0pt}

\setlist[itemize]{leftmargin=1.3em,itemsep=2pt,topsep=3pt,parsep=0pt}
\setlist[enumerate]{leftmargin=1.4em,itemsep=2pt,topsep=3pt,parsep=0pt}

\setlength{\parskip}{3.5pt}
\setlength{\parindent}{0pt}
\setlength{\bibsep}{2pt plus 1pt}
\def\bibfont{\small}

% Header / Footer
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}

\newcommand{\fellowshipheader}[3]{%
  % #1 = Proposal Title, #2 = Author & Affiliation, #3 = Target Fellowship & Year
  \begin{flushleft}
    {\sffamily\bfseries\Large\color{black} #1}\\[4pt]
    {\sffamily\small\color{muted} #2 \hfill #3}
  \end{flushleft}
  \vspace{-4pt}
  {\color{accent}\hrule height 1.2pt}
  \vspace{6pt}
  \fancyfoot[L]{\sffamily\footnotesize\color{muted} #2}
  \fancyfoot[R]{\sffamily\footnotesize\color{muted} #3 \;\textbar\; Page \thepage{} of \pageref{LastPage}}
}

% Highlight box for central thesis / research questions
\newcommand{\thesisbox}[1]{%
  \vspace{3pt}%
  \noindent\colorbox{calloutbg}{%
    \parbox{\dimexpr\linewidth-2\fboxsep\relax}{%
      \vspace{2pt}#1\vspace{2pt}%
    }%
  }%
  \vspace{4pt}%
}

\newcommand{\award}[1]{\textbf{\color{awardred}#1}}
