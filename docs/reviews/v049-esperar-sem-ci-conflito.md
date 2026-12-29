---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-sem-ci-conflito
commit: 7aca13679d5e5687f454c5540f263bded7bd8a90
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: esperar-sem-ci-conflito (PR 1909, E1.4323)

## Achados
- A1 (recomendado) skills/esperar-estado/SKILL.md:32 · `UNKNOWN` (merge ainda em cálculo) cai no "Senão": quem espera procura a rodada e pode não ver o conflito nessa leitura. Não acusa conflito falso. O `envio-longo.md` já manda reler no `UNKNOWN`; aqui falta dizer o mesmo.
- A2 (recomendado) tests/test_esperar_estado.py:237 · O texto do PR diz "mutante declarado", mas o segundo commit retirou a spec de `tests/mutantes/`. Corrigir a frase do PR; o teste novo segue provando o texto.

## Parecer
Aprovado. O diff muda só a linha `fim=sem-ci` da skill, com teste e fragmento; o laço não muda.

Os quatro trechos encurtados, comparados antes e depois; nenhum perdeu regra:
- Descrição: saiu só redundância; os gatilhos de uso ficaram.
- Regra 4: o `grep` do log saiu da regra, mas o laço inteiro está em "O envio longo", na mesma página, para onde "(abaixo)" aponta. Seguem na regra o mesmo turno, a proibição do `pgrep -f` e a de encerrar com processo pendente.
- Regra 6: saiu "a saída avisa", que é explicação; o `envio-longo.md` ainda diz "O aviso é a saída da tarefa".
- "O laço do PR": "na pasta do repositório" virou "no repositório", com o mesmo sentido.

Estado desconhecido: o texto só manda trazer a base em `DIRTY`, então `UNKNOWN` não leva a diagnóstico errado; no pior caso repete o comportamento anterior ao PR (A1). A leitura vem depois de quatro voltas sem check, o que dá tempo ao cálculo na maioria dos casos. Isso foi concluído pela leitura: não havia PR aberto em conflito para observar. Os PRs em rascunho abertos aparecem como `BLOCKED`, e não com um estado próprio de rascunho.

Coerência: `fim=conflito` no `envio-longo.md` já manda trazer a base e enviar de novo, e a `R-FLUXO` admite a base antes do merge em caso de conflito.

afrouxamento real: não. Nenhuma guarda, asserção ou proibição saiu; a linha mudada acrescenta uma leitura antes da busca da rodada, e os trechos encurtados mantêm as regras.

Provas:
- `tests/test_esperar_estado.py`: 34 testes, verde.
- Retirada a frase nova da linha 32 da skill, o teste novo falha; a skill foi restaurada.
- `gh pr checks 1909`: concluídos e verdes no head; resta pendente só a espera do parecer.

- ci: 7aca13679d5e5687f454c5540f263bded7bd8a90 verde
