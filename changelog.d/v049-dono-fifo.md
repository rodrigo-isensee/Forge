### Corrigido
- decisoes --abertas e a busca nos outros pedidos do anotar leem só arquivo regular (os.open com O_NOFOLLOW e O_NONBLOCK, fstat e S_ISREG em _ler_com_teto): FIFO em docs/pedidos não trava mais e vira o aviso ilegível, com rc 0 (v049 E1.491, I-050 e I-051).
