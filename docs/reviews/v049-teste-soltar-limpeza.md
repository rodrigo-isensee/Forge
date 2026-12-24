---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-soltar-limpeza
commit: 5d1e601e70656e6c9d5a2e0436a178465205c1a4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-teste-soltar-limpeza (E1.3685, PR 1701)

## Parecer
Aprovado, sem achados. O diff muda só `tests/test_jarvis_soltar.py` (+59 -3) e traz o fragmento do changelog; classe T no `forge-check classe`.

- ci: 5d1e601e70656e6c9d5a2e0436a178465205c1a4 verde

O run 51506720228 tem esse `headSha` e concluiu com sucesso; no `gh pr checks 1701` só `bateria (espera parecer)` está pendente.

## O que foi conferido
- **A espera cobre todo filho do atalho?** Sim, nos casos que abrem o atalho por `abrir_em_grupo`, os únicos que mandam sinal a ele. A ponta do cano passa por `pass_fds` e é herdada em qualquer grupo de processos; o teste fecha a sua cópia no `finally`, e os dois atalhos não fecham nem redirecionam descritor acima de 2. O limite, lido no código: processo aberto por um Python do atalho não herda a ponta (`close_fds` é o padrão do `subprocess`). Nestes testes isso alcança só o `git` falso, que sai na hora e pelo qual o Python espera.
- **Os casos que usam `rodar`** ficam sem a espera nova: ali o atalho termina sozinho, sem sinal, e o `gh` roda em primeiro plano.
- **Ordem da limpeza:** as limpezas rodam da última para a primeira: matar o laço, esperar e matar o atalho, esperar o fim do cano, fechar o cano e, por fim, apagar a pasta.
- **O teto de 30 s serve?** Sim: passa do `timeout 20` do `gh auth token`, o filho que causou a queda. O `forge-doutor`, de teto maior no atalho, é falso nestes testes e sai na hora.
- **O filho que não sai reprova sem travar?** Sim: o `select` tem teto e a asserção falha; as limpezas seguintes ainda rodam. O teste novo prova isso com teto de 0,5 s.

## Execução
- Os 2 testes novos e os 4 que usam `abrir_em_grupo`: 3 voltas, 6 de 6 verdes em cada uma (cerca de 7 s por volta).
- Em cópia descartável, sem a linha que registra a espera: os 2 testes novos caem. Sem o `pass_fds`: os 2 caem também.
- Não reproduzi o `Errno 39` original nem a contagem de 5 em 260 voltas, que é medida do autor. Não rodei a suíte nem a mutação completas.

## Afrouxamento
Afrouxamento real: não. Nenhuma asserção, teste ou regra sai; não há `skip`, repetição nem erro de limpeza ignorado, e filho que sobra passa a reprovar.
