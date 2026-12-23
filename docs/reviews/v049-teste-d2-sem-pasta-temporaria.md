---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-d2-sem-pasta-temporaria
commit: 096e49eb50b226ab525b49b539599a68929353c9
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049-teste-d2-sem-pasta-temporaria (PR 1691, E1.3561)

## Parecer
Aprovado, sem achados. O diff muda só `tests/test_pre_envio_brief.py` e o fragmento do changelog; nenhum código de produção.

**Afrouxamento real: não.**

- **Um `-d2` de verdade ainda reprova?** Sim. `conferir_sem_d2` troca só o valor literal do `TMPDIR` por `<tmp>`. Em sonda sobre o brief gerado, reprovaram `-d2`, `--d2` e um `-d2` no nome do arquivo de log dentro da própria pasta temporária. O teste novo prova as duas opções injetadas antes de `--pronto`.
- **Os três asserts mantêm a força?** Sim. As três cadeias são as mesmas e seguem conferidas na saída inteira; acrescentadas ao brief, cada uma reprovou. O único texto que deixa de ser conferido é o caminho da pasta, que vem do ambiente e não do gerador (`provas_do_pq`, em `bin/forge-check`).
- **O conserto cobre a causa?** Sim. O módulo passou com o `TMPDIR` da sessão e com ele numa pasta `forge-partes-d2aeg98i` (40 testes em cada rodada). `TMPDIR` ausente, vazio, `/` e com barra final também passam. A raiz temporária do caso não aparece no brief: com `-d2` no nome dela, a conferência passa.
- **O teste novo prova algo?** Sim. Ele afirma que a pasta está no brief e que a injeção mudou o texto, então não passa por vazio.

Suíte e mutação lidas no CI do PR, não refeitas aqui.

- ci: 096e49eb50b226ab525b49b539599a68929353c9 verde
