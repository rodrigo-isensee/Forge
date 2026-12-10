---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-isolamento-prova-falsa
commit: 8a41134db97fda2d823c385f73c4a22dc7d79c8e
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049-isolamento-prova-falsa (E1.584, PR 1260)

Escopo: `d2dd4dd2..8a41134d` (1 commit): `provar_isolamento` em `scripts/preparar-estacao.sh`, 4 testes em `tests/test_preparar_estacao.py`, a spec nova `tests/mutantes/v049-isolamento-prova-falsa.json`, o alinhamento da guarda de contagem na spec `tests/mutantes/v048-ambiente-caminhos-do-isolamento.json` e o fragmento de changelog. Os 2 commits seguintes do remoto (`6100fe56`, `74f8a4c0`) só trazem os pareceres de QA e de review.

- ci: 8a41134db97fda2d823c385f73c4a22dc7d79c8e verde
- detalhe: workflow CI, run 47551560849, success no head revisado (suíte 10/10, baterias, instalação); Catraca run 47551560788 success. Teste afetado rodado na cópia própria: `tests.test_preparar_estacao`, 30 testes OK.

## Gatilhos
Gatilhos: controle do Forge mudado (prova do isolamento do Bash, leitura negada de credenciais).

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. **Afrouxa: não.** A prova fica mais estrita nos dois pontos (variável de teste recusada, contagem relativa no lugar de "existe ponto de montagem"); nenhuma regra com ID tocada.

Ataques do corpo do PR, conferidos contra o código e o teste de cada um:
- **Entrada forjada (A1):** `scripts/preparar-estacao.sh:542` recusa `FORGE_MONTAGENS` definida, inclusive vazia (`${...+x}`), antes de qualquer abertura do bwrap e antes do "nada a provar". Com isso, o `${FORGE_MONTAGENS:-/proc/self/mountinfo}` de `:559` só lê outro arquivo quando o bwrap falso dos testes a define lá dentro; o bwrap real não injeta variável. Teste: `test_forge_montagens_vinda_de_fora_e_recusada_com_a_causa` (mountinfo forjado mais bwrap que não esconde: rc 1, cita o conserto).
- **Estado mentindo (A2, A3):** `:561` conta os pontos de montagem de cada caminho numa abertura sem nada escondido (o `--ro-bind / /` do bwrap é recursivo, então o volume já montado aparece); `:572` exige contagem estritamente maior lá dentro. Volume montado fora sem montagem por cima reprova com `ja-montado`; com o `--tmpfs` por cima a contagem sobe e passa. Testes: `test_pasta_ja_montada_fora_que_o_isolamento_nao_cobre_reprova_com_a_causa` e `test_pasta_ja_montada_fora_que_o_isolamento_cobre_passa`.
- **Leitura que falha (A4):** abertura de contagem com rc diferente de 0 não segue (`:563`) e cai na mensagem do bwrap; contagem ausente vira `x` (`:565`) e o `[ -gt ]` com erro silenciado em `:572` falha fechado (`nao-escondido`). Testes: `test_abertura_de_contagem_que_falha_reprova_com_a_causa_dela` e `test_prova_nao_da_verde_falso_se_o_comando_nao_rodou_dentro`.
- **Regressão do v048 (A5):** os `test_prova_nao_da_verde_falso_com_*` seguem verdes no CI e na cópia; a guarda de contagem continua coberta pelas duas specs de mutante (os mutantes rodam no CI).

Conferido além do PR:
- `antes` junta a saída de erro (`2>&1`, `:561`): uma linha de aviso do bwrap com rc 0 desloca as contagens, mas a linha não numérica cai num caminho e o `[ -gt ]` falha fechado; linha sobrando no fim é ignorada. Só dá vermelho falso, nunca verde falso.
- Sem injeção: o texto de `conta` é constante (aspas simples); caminhos e contagens vão como argumentos posicionais ao `sh` de dentro, e `PONTO` chega ao awk por `ENVIRON`, não pelo programa. Caminho com tab, quebra de linha ou barra invertida (escapados no mountinfo, só o espaço é traduzido) nunca casa: contagem 0 antes e depois, vermelho.
- Janela entre as duas aberturas (montagem feita no meio) exige quem já monta na estação, isto é, root local: fora do modelo.

## Riscos aceitos e ferramentas
Sem risco aceito. Lacuna já declarada no PR: o bwrap real não abre neste sandbox, então a contagem foi exercida só com o bwrap emulado; vale rodar `--prova-isolamento` no container (não bloqueia: o caminho real é o mesmo código, e a falha dele dá vermelho). Varreduras de segredo, SAST e workflows não estão no PATH desta estação (lacuna registrada; rodam no CI); revisão estática manual do diff inteiro.
