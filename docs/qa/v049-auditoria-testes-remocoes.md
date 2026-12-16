---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-auditoria-testes-remocoes
commit: 67cccf15c3b6dc62faad3c1bf9f6f6cda6749727
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-16
---
# QA: v049 (E1.2567, PR 1561, auditoria dos testes: juntar, tirar ou manter)

Entrega só de documento: `docs/avaliacoes/auditoria-testes-2611-remocoes.md`, sem teste nem código mudado. Conferi cada linha da lista (T-1 a T-10, F-1, F-2) contra os arquivos da branch, sem rodar suíte (ordem do dono; o CI do PR cobre). Do Revisar-sha ao head `21aa4995` só muda `docs/reviews/` (`git diff --stat`).

- ci: 67cccf15c3b6dc62faad3c1bf9f6f6cda6749727 verde
`gh pr checks 1561` no head: suíte 10/10, instalação, mutação (lista e diff), catraca (conferência), bateria (passos, python 3.14, verificações longas, pareceres) verdes; só "bateria (espera parecer)" pendente. Runs CI e Catraca do `67cccf15`: success.

## Achados
- A1 (recomendado) docs/avaliacoes/auditoria-testes-2611-remocoes.md:43 · T-2 diz que tirar o módulo deixa a frase de R-DECISAO sumir sem alarme, mas ela já é invariante em `tests/config.json:716`. Só as 3 frases da skill modo-iniciante ficam sem guarda; corrigir a pergunta ao dono.
- A2 (recomendado) docs/avaliacoes/auditoria-testes-2611-remocoes.md:49 · T-8: `CoberturaDaCatraca` (6 testes) é a única cobertura da guarda PREPUSH-LEVE-COBERTURA-CATRACA, só do patch PP1 e fora do hook; o fd e o intervalo seguem em `test_prepush_unico`. Dizer isso na pergunta.

## Critério → teste → resultado
Sem especificação UX nem `CA-n` (documento de auditoria); a obrigação do brief vira duas conferências.

| Critério | Teste (conferência) | Fronteira protegida | Resultado |
|---|---|---|---|
| Lista confere com o código | T-1 `ParecerCurto.test_os_dois_modelos_seguem_iguais` existe e duplica em bytes `test_modelos_citados` (linha 46); T-2 1 teste, 0,0 s; T-3 e T-4 nos dois módulos; T-5 título 1x em `config.json`; T-6 2 frases em `config.json:333-334`; T-7 `test_testes_tocados.py:1223` e `bin/forge-testes:82`; T-8 12 testes e `patches/prepush-unico.patch` presente; T-9 5+5+4=14 testes, `testes_fora_do_ci` `{}`, pesos 26,5+5,7+37,0; T-10 2 testes, 23,4 s | contagens e caminhos | passou |
| Números de hoje | 427 arquivos `test_*.py`, 10.641 métodos (AST), 1.857 specs, 12.404 mutantes, `pesos-d4.json` 366 entradas: iguais ao documento | n/a | passou |
| Nenhum "tirar" é a única cobertura de guarda | T-1, T-5 (duplicata/invariante) e T-3, T-4, T-6 (comportamento ou frase no invariante) cobertos; T-2 cobertura parcial (A1); T-8 única guarda do PP1, já condicionada a o dono descartar o patch (A2); T-7 prova frase falsa; T-9 e T-10 marcados manter | guarda única | passou (com A1 e A2) |
| Nada removido ou mudado | `git diff --stat` do PR: 1 doc novo, 1 fragmento, 2 pareceres; zero arquivo em `tests/` | n/a | passou |
| Divergência do brief anterior (seção 0) | `docs/avaliacoes/auditoria-testes-2611.md` existe na base | n/a | passou |

Vermelho antes do verde e mutação: não se aplicam (nenhum teste ou regra de código novo).
Janela de carga: não se aplica (sem rodada de E2E ou velocidade).
