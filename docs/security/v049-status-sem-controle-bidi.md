---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-status-sem-controle-bidi
commit: 3e9180cfe706874626be96b93be31d39cde74f58
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3141, PR 1627, primeira rodada)

Gatilhos: nenhum da lista da R-SEGURANCA (`bin/forge-status` não é caminho protegido); revisão pedida pelo brief: texto do repositório impresso no terminal do dono pela statusLine.

- ci: 3e9180cfe706874626be96b93be31d39cde74f58 verde (suíte 10/10, instalação, baterias, mutação das specs do diff, catraca). Só `bateria (espera parecer)` e `pareceres` ficam pendentes, à espera dos pareceres deste head.

Lido: o diff inteiro contra a `develop` (2 commits, 4 arquivos) e `bin/forge-status` inteiro, com todos os chamadores de `sem_controle` (`:78`, `:123`, `:193`, `:194`).

## O que o PR fecha
- `bin/forge-status:54`: a classe passa a incluir U+200B a U+200F, U+202A a U+202E e U+2066 a U+2069, as faixas exatas do requisito R1081-RTL-NO-STATUS. Os sobrescritos e isolados (o caminho de inversão de texto) saem como espaço, antes do corte de 60.
- Teste: `tests/test_forge_status.py`, `test_marca_bidirecional_vira_espaco`. Rodado aqui, os 12 testes do arquivo passam; com o `bin/forge-status` da base (034ce1de4) o teste novo falha (vermelho provado).
- Spec de mutante `tests/mutantes/v0441-review-3.json` (guarda "status: C1 filtrado"): o `de` agora é prefixo único do padrão novo e o `para` ainda tira a faixa C1. Aplicado à mão, `test_controle_c1_vira_espaco` falha: a guarda segue viva.

Afrouxamento real: não. A classe nova é superconjunto da antiga; nenhum teste sai; a guarda do mutante ajustado continua morta pelo mesmo teste.

## Sondas fora da classe (o que ainda passa)
Rodei `bin/forge-status --raiz <pasta>` sobre um projeto de teste no scratchpad. Saída em `ascii()`:
- Nome do arquivo do pedido com ESC, OSC e U+202E (`docs/pedidos/x<ESC>]0;T<BEL><U+202E>.md`): sai cru no início da linha.
- Título de seção do `KANBAN.md` com ESC `[31m` e U+202E (a coluna do pedido): sai cru.
- Na linha do Histórico, passam U+061C (marca de letra árabe, que é Bidi_Control no Unicode, como U+200E e U+200F), U+2028, U+FEFF, U+2060, U+00AD, U+206A e a faixa de tags U+E0000. Nenhum desses inverte texto nem injeta sequência; o U+061C reordena números e neutros vizinhos, como o U+200F já coberto.

## Achados
- A1 (recomendado) bin/forge-status:79 · fora do delta (G1.2): cartão. O nome do pedido (arq.stem) e a coluna do KANBAN.md saem sem sem_controle; ESC, OSC e U+202E chegam ao terminal (sonda no detalhe). Passar a linha montada inteira por sem_controle, como em :123 e :194.
- A2 (recomendado) bin/forge-status:54 · não explorável: U+061C é Bidi_Control fora da classe; só reordena números e neutros, sem sobrescrever direção, e o requisito lista as faixas cobertas. Somar U+061C e U+2028, U+2029, U+2060 a U+2064, U+FEFF à classe.

## Sondas

## Detalhe dos achados
**A1 · baixa · campo da linha sem filtro.** Evidência: `bin/forge-status:79` monta `f"{arq.stem} · {coluna}..."` e só o `texto_` passou por `sem_controle` (`:78`). A coluna vem do título `## ` do `KANBAN.md` (`:61`), que aceita qualquer caractere, e o nome do arquivo vem do `glob` (`:72`). O código é anterior ao PR (igual na base 034ce1de4).
- Caminho de ataque: um contribuidor do projeto faz entrar, por PR, um arquivo `docs/pedidos/` com ESC no nome ou um título no `KANBAN.md` com ESC; o git grava o nome no checkout. A statusLine do dono imprime a sequência: muda o título da janela, esconde ou colore texto, inverte a linha e, nos terminais que aceitam OSC 52, escreve na área de transferência. Depende de o PR passar pela revisão e de a statusLine repassar a sequência ao terminal; não provei esse último trecho, por isso não marco como não explorável.
- Sonda: a entrada de "Sondas fora da classe". Esperado: nenhum caractere de controle nem bidi na saída. Obtido: `'x\x1b]0;T\x07\u202e \xb7 fora do quadro ...'` e `'ok \xb7 Em \x1b[31mand\u202eamento \xb7 ...'`.
- Correção mínima: em `bin/forge-status:79`, aplicar `sem_controle` à linha montada (ou a `arq.stem` e a `coluna`), com teste que cria o pedido de nome com ESC e a seção com U+202E. Esforço P. Dono: `tech-lead`. Por estar fora do delta, vira cartão e não segura o merge deste PR.

**A2 · informativa no impacto, registrada como recomendada.** Evidência: `bin/forge-status:54`. Sem caminho de inversão: o U+061C é uma marca, não um sobrescrito; os demais são invisíveis ou separadores. Correção mínima: somar `\u061c\u2028\u2029\u2060-\u2064\ufeff` à classe e ao teste novo. Esforço P. Dono: `tech-lead`. Vira cartão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura, os testes do arquivo e a sonda local (sem rede). Mudança sem segredo nem dependência, por isso não rodei a varredura de segredos nem a de dependências.
