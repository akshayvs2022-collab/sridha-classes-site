# Add a test in one step

Create one JSON file in this folder. The pipeline validates it, generates the test page and question data, and adds its card to the UPSC 2027 batch automatically.

Required package fields: `slug`, `title`, `subject`, `minutes`, `marksPerQuestion`, `penalty`, `questions`.
Each question: `id`, `q`, exactly four `options`, `answer` (0=A, 1=B, 2=C, 3=D), `explanation`.
See `tests/sample-package.json` for the package format.
