### Corrigido
- `forge-fechar` compara o patch com `git patch-id --verbatim`: base que muda só o recuo do contexto passa a exigir a revalidação dos pareceres; o merge da base sem mudança no patch continua a reaproveitá-los, e o git anterior ao 2.39, sem a opção, para o fechamento (v052 E900.912).
