% MIT License — Adapted from ethancecchetti/nsf-grfp-tex (Copyright 2018 Ethan Cecchetti)
% Formats a strict 2-page NSF GRFP Research Plan (11pt Times, 1-inch margins, compact inline headers).

\def\fileversion{1.3}
\def\filedate{2020/08/10}

\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{nsf-grfp}[\filedate\space Version \fileversion\space adapted from Ethan Cecchetti]

\LoadClass[11pt,onecolumn,oneside,final]{article}

\RequirePackage{mathptmx}
\RequirePackage[scaled=.90]{helvet}
\RequirePackage{inconsolata}
\RequirePackage{sectsty}
\RequirePackage[numbers,sort&compress]{natbib}
\RequirePackage{calc}
\RequirePackage{microtype}
\RequirePackage[letterpaper,margin=1in]{geometry}
\RequirePackage{graphicx}
\RequirePackage{xcolor}
\RequirePackage[hidelinks]{hyperref}

\frenchspacing

\newlength{\titlegap}
\newlength{\secpargap}
\newlength{\secskipabove}
\newlength{\secskipbelow}
\newlength{\subsecskipabove}
\newlength{\subsubsecskipabove}

\setlength{\titlegap}{0em}
\setlength{\secpargap}{0.8em \@plus 0.2em \@minus 0.2em}
\setlength{\secskipabove}{0.8em \@plus 0.4ex \@minus 0.4ex}
\setlength{\secskipbelow}{0.2em \@plus 0.4ex \@minus 0.4ex}
\setlength{\subsecskipabove}{0.8em \@plus 0.4ex \@minus 0.2ex}
\setlength{\subsubsecskipabove}{0.4em \@plus 0.4ex \@minus 0.2ex}

\newcommand{\grfpyear}[1]{\def\@GrfpYear{#1}}
\def\@GrfpYear{\the\year}

\def\maketitle{%
  \newcommand\@DateText{NSF GRFP \@GrfpYear}%
  \newlength{\@titlewidth}%
  \setlength{\@titlewidth}{\textwidth - \maxof{\widthof{\@author}}{\widthof{\@DateText}}*2}%
  \addtolength{\@titlewidth}{-2em}%
  \begin{center}%
  {\@author}\hfill{\@DateText}\\[-\baselineskip]%
  \parbox[t]{\@titlewidth}{\centering\bfseries\@title}%
  \vspace{\titlegap}%
  \end{center}%
}

\setlength{\bibsep}{0.4ex plus 0.2ex}

\def\section{%
  \@startsection{section}{1}{\z@}%
                {-\secskipabove}{\secskipbelow}%
                {\normalfont\normalsize\bfseries}%
}
\def\subsection{%
  \@startsection{subsection}{1}{\z@}%
                {-\subsecskipabove}{-\secpargap}%
                {\normalfont\normalsize\bfseries}%
}
\def\subsubsection{%
  \@startsection{subsubsection}{1}{\z@}%
                {-\subsubsecskipabove}{-\secpargap}%
                {\normalfont\normalsize\bfseries}%
}
\def\paragraph{%
  \@startsection{paragraph}{1}{\z@}%
                {0em}{-\secpargap}%
                {\normalfont\normalsize\bfseries}*%
}

\def\bibfont{\fontsize{10}{12}\selectfont}
