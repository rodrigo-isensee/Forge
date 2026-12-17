---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-decisao-fala-com-caminho
commit: b936b80a475996921ef019e633dcbc5e426dfcdd
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-16
---
# Review: v049, PR 1566 (decisão que cita a fala pelo caminho), revalidação da volta 2

Etapa E1.2604. Revalidação (H3): lido só o delta de `forge-check parecer delta docs/reviews/v049-decisao-fala-com-caminho.md`, no domínio `bin/forge-check`, `changelog.d/v049-decisao-fala-com-caminho.md`, `tests/mutantes/v049-decisao-fala-com-caminho.json`, `tests/mutantes/v049-decisao-fala-com-caminho-2.json` e `tests/test_forge.py`; revisto o trecho `5df68dbf..b936b80a` (o registro do bug do QA em `84c09b82` e a correção do A3 da segurança em `b936b80a`). Este parecer substitui o aprovado em `6d02e10c` e o de `5df68dbf`, que não foi publicado.

## Parecer
**Aprovado.** O A3 da segurança está resolvido, sem afrouxar nenhuma recusa.

- `fala_existe` (`bin/forge-check:9467`) troca `real.is_file()` por `arquivo_existe(real)` (`:2876`, que já trata `OSError` e `ValueError` como "não achou", C-11): nome de pasta acima do limite do sistema sai `(ausente)` no aviso informativo, sem traceback. Reaproveita o auxiliar que já existe, sem duplicar mecanismo.
- Teste novo `test_fala_com_nome_de_pasta_longo_sai_ausente_sem_traceback` prova por rc e saída (rc 0, sem `Traceback`, `(ausente)`) e chama `fala_existe` com um falso de `Path.is_file` que reproduz o `ENAMETOOLONG` do 3.12, porque o 3.13 ou mais novo já engole o erro: o teste vale em qualquer versão e não lê a fonte.
- Guardas do diff: o `de` dos mutantes da condição em `:9467` acompanha o texto novo nas duas specs, e `tests/mutantes/v049-decisao-fala-com-caminho-2.json` ganha o mutante que volta o `real.is_file()`. Rodado à mão: com essa troca o teste novo cai em `OSError: [Errno 36] File name too long` (morto); restaurado, `tests.test_forge.DecisoesCobradas` e `tests.test_forge.AntiDuplicacao` dão `Ran 37 tests ... OK` (Python 3.14).
- Tamanho: 1 linha de código trocada no delta; um comportamento só, dentro do H1. Fragmento do `changelog.d/` atualizado com o caso do nome longo. O registro do bug do QA (`docs/qa/bugs/`) fica fora do domínio do review.
- CI do head: run 49945009654, suíte 10/10, instalação, verificações longas, mutação das duas specs do diff e catraca (conferência) verdes; pendente só `bateria (espera parecer)`.

- ci: b936b80a475996921ef019e633dcbc5e426dfcdd verde
