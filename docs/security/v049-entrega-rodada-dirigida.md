---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-rodada-dirigida
commit: 32f94b835ca4a3cd4dd820f197fae8699a6b6a4d
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (rodada dirigida na prova de mutação, PR 1288, E1.785)

Gatilhos: controle do Forge (a prova de mutação que o `forge-check entrega --mutantes` aceita).

- lido: o diff 083fb382..32f94b83 inteiro (`bin/forge-check` `motivo_da_mutacao`, o teste novo, a spec de mutantes e o fragmento do changelog); relidos `motivo_da_prova` (bin/forge-check:4334) e, em `bin/forge-mutante`, `escolher`, `dirigir`, `limitar`, `provar`, `veredito` e `com_log`, para achar o que a rodada imprime quando não roda a spec inteira.
- ci: `gh pr checks 1288` no head 32f94b83: suíte 10/10, instalação e bateria longa pendentes. Não aprovaria com o CI pendente; o veredito sai reprovado pelo A1, que não depende do CI.
- rodado aqui: `tests.test_forge_mutante_log_branch` (11 testes, OK) e as sondas S2 e S3, fora da árvore, com a ferramenta da branch e o `motivo_da_prova` do `bin/forge-check` da branch.
- afrouxa: não.

## Achados
- A1 (bloqueante) bin/forge-check:4363 · explorável: S3. O `--base` num commit da branch depois da spec, com o arquivo do mutante tocado de novo, não imprime `fora do diff:` mas corta os testes do mutante (`testes fora dos módulos do diff:`, bin/forge-mutante:1353); o equivalente que a spec inteira dá inválido sai rc=0 e a entrega aceita.

## Sondas
- S3 · `forge-mutante <spec> --base <commit da branch após a spec> --log`, equivalente morto só por teste fora do mapa do arquivo retocado · espera: recusa · obtido: rc=0, log com `testes fora dos módulos do diff:` e sem `fora do diff:`, motivo None (a spec inteira: rc=2)

## Detalhe dos achados
**S2 do parecer v049-mutante-log-por-branch: fechada.** A mesma sonda de antes (mutante sobrevivente em arquivo fora do diff de um `--base` intermediário) agora sai recusada: "rodada dirigida parcial (`fora do diff:` do --base): a prova é a spec inteira". O teste `test_base_num_commit_da_branch_deixa_o_sobrevivente_fora_e_a_entrega_recusa` a reproduz e a spec de mutantes da branch guarda a linha nova.

**A1 (bloqueante, média).** Evidência: bin/forge-check:4363 recusa só a linha `fora do diff:`; `dirigir` passa cada mutante por `limitar` (bin/forge-mutante:1323, :1347-1354), que deixa só os testes dos módulos que o plano dirigido mapeia para o diff e imprime `testes fora dos módulos do diff:`. Menos testes nunca salva um mutante comum (o que morre com o subconjunto morre com todos), mas solta três classes que a spec inteira reprova: o mutante declarado equivalente (sobrevive ao subconjunto e sai `equivalente`, rc=0; S3), o mutante de várias trocas cujo par morre sozinho num teste cortado (sai `morreu` em vez de inválido) e o controle vermelho num teste cortado. Caminho de ataque: o autor da entrega roda `--base` num commit da própria branch depois da spec, retoca o arquivo do mutante e entrega o log; a entrega aceita a prova sem a spec inteira. É o mesmo contorno da S2 por outra linha. Correção mínima (esforço P, dono: o dono do `forge-check entrega`, tech-lead): em `motivo_da_mutacao`, recusar a rodada dirigida pela raiz, o log com `(?m)^base=\S+ mb=` (todo `--base` com SPEC imprime essa linha antes de `fora do diff:` e de `testes fora dos módulos do diff:`; a prova da entrega é a spec inteira, sem `--ids` nem `--base`, como já dizem os `pronto.md` das stacks); a linha `fora do diff:` pode ficar como redundância. Teste: a S3 (equivalente com o teste que o mata fora dos módulos do arquivo retocado) recusada.

**Outras formas parciais conferidas, sem achado:** `--ids` (`só os ids:`, já recusado); spec diferente da do commit (o `spec=<sha256>` não bate com o blob da branch, ou a árvore suja recusa antes de rodar); `--rev` de outro commit (`rev=` diferente do head); rodada interrompida ou com a árvore mudada (sem `rc=0` no fim); prazo curto ou teste pulado (`sem veredito`, rc=2); `--base` no Base-sha (a spec está no diff, todos os mutantes entram e o mapa da spec inclui todos os testes dela, sem corte). Log escrito à mão continua limite conhecido da prova por log.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Varredura de segredo, SAST e de workflow fora do PATH (lacuna registrada; o diff não toca workflow nem dependência). Revisão estática do diff e das funções da rodada dirigida; sondas locais em repositório descartável.
