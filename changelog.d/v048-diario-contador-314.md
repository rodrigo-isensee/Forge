### Corrigido
- teste do custo do corpus: o contador não conta duas vezes o filho do subprocess.run que sai por os.posix_spawn (Python 3.13+), e o diário volta a passar no 3.14; o os.posix_spawn chamado direto pelo código medido segue contado (v048 E14.513)
