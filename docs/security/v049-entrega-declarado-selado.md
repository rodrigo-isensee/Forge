---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-declarado-selado
commit: 19851bdadf6ac3fa34e62a28f8246e2fe0e54d6a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049 (E1.1752, PR 1430, PR-1 do ENTREGA-SEM-DECLARADO-VIRA-CONFIRA: X1 e X5)

Primeira rodada, no head 19851bda (diff 8dfdee79..19851bda: bin/forge-check, bin/forge-testes, tests/test_entrega_declarado_selado.py, tests/test_selo_e_entrega.py, tests/mutantes/v049-entrega-declarado-1.json, changelog.d). Conferido contra docs/security/ameacas/entrega-sem-declarado.md (§4, linha PR-1, requisitos a-d). X1 e X5 fechados como o modelo pede. Fica uma recomendação não explorável, sobre os briefs anteriores da união (A1). Aprovado.

Gatilhos: controle protegido (bin/forge-check), `forge-check entrega` como controle de escopo, decisão de qual brief vale como declarado.

- ci: 19851bdadf6ac3fa34e62a28f8246e2fe0e54d6a verde

## Achados
- A1 (recomendado) bin/forge-check:12180 · não explorável: os briefs anteriores da união (escopo_das_voltas) não passam pela checagem de Base e Base-sha; o brief selado de uma encarnação velha da branch declara na forma antiga. O portão --pedido já faz igual. Cartão do PR-4.

## Sondas

## Detalhe dos achados
Requisitos do PR-1 (modelo de ameaças §4):
- (a) X1: o gatilho é `etapa == "codigo" and not briefs` (bin/forge-check:4184). O declarado vem de `declarado_da_entrega`, chamada pelas duas formas (bin/forge-check:4211-4220 e :12596). Os testes `test_x1_arquivo_fora_do_declarado_reprova_sem_brief` (rc 1, fora) e `test_etapa_de_portao_segue_confira` (review segue confira) provam isso. Em tests/mutantes/v049-entrega-declarado-1.json, os mutantes que provam são o da troca por ETAPAS_DE_CODIGO, o que tira o `not briefs` e o que passa `declarado=None`.
- (b) X5: o brief achado só declara com Base e Base-sha iguais aos passados (bin/forge-check:4204). Se forem diferentes, a saída mostra `não declara (X5)` e o escopo fica `confira`. O teste é `test_x5_brief_com_outro_base_sha_nao_declara`. O mutante é o que troca o Base-sha do brief pelo passado (no mesmo arquivo de mutantes). Não há teste nem mutante para Base diferente com Base-sha igual. Não abro achado: a comparação é uma tupla só e o Base-sha basta para separar as encarnações.
- (c) O pedido é lido por `ler_pedido_do_selo`, com teto (bin/forge-check:4197). Pedido ilegível dá rc 2 sem traceback. Teste `test_pedido_ilegivel_sai_rc_2`. O mutante é o que estreita o except.
- (d) A forma `--pedido` não muda. `cmd_entrega_conferir` passa o mesmo `achado` (bin/forge-check:12565-12571) e imprime as linhas dos anteriores na mesma ordem, antes de `linhas_de_entrega`. A composição `do_autor or anexo_do_brief_do_portao` ficou idêntica.
- Selo: o brief só conta com o sha256 dos bytes igual ao do Histórico (`briefs_selados`, bin/forge-check:12157). Um brief editado na worktree do autor não declara. Teste `test_brief_editado_depois_do_selo_nao_declara`. O mutante é o que tira a comparação do sha256. Um brief de outra etapa também não declara (`test_brief_de_outra_etapa_nao_declara`).
- tests/test_selo_e_entrega.py:1085-1088: a volta passa a gravar em `docs/notas/`, que está no declarado do fixture. É ajuste de teste e não afrouxa nada.
- bin/forge-testes:180: o teste novo entra no grupo FORGE_CHECK.

A1, em detalhe. Evidência: o filtro de anteriores em bin/forge-check:12180 cobre Branch (nome), Etapa e Pedido, mas não Base nem Base-sha. Caminho: a branch é apagada e recriada com o mesmo nome no mesmo pedido, e a nova encarnação ganha um brief selado de codigo com o Base-sha novo. Esse brief passa na checagem de :4204, e os briefs da encarnação velha entram na união. Severidade baixa. Quem cria a situação é o Jarvis, e o autor não consegue selar um brief. O veredito da forma antiga fica igual ao do portão `--pedido`, que já tinha esse comportamento antes do PR. Correção mínima, a decidir no PR-4: filtrar os anteriores pelo Base-sha do brief achado. Antes, é preciso confirmar se uma volta legítima pode trazer outro Base-sha depois de um merge da base, porque o filtro quebraria essa volta. Esforço P. Dono: o autor do PR-4. Correção ao modelo de ameaças §4, linha PR-4, item (2): a branch recriada só cai pelo requisito (b) quando o brief mais recente é o da encarnação velha.

Sonda do A1, não bloqueante e por isso fora do bloco `## Sondas`. No fixture `DeclaradoSelado`, gravei o brief 1 (`hooks/`, Base-sha `0`×40) e o brief 2 (`tests/test_x.py`, Base-sha certo), mudei `hooks/guarda.py` e rodei a forma antiga, etapa codigo. Esperado: o brief 1 não declara. Obtido: rc 0, `escopo: ok (declarado no brief: hooks/) "hooks/guarda.py"`, com o brief 1 listado como anterior unido.

Rodei no head: `python3 -m unittest tests.test_entrega_declarado_selado`, 11 testes, OK. A suíte inteira ficou com o CI: run 49074334622, headSha 19851bda, conclusion success, instalação incluída. Pendem só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. A revisão foi estática, mais uma sonda local em fixture temporário. Não rodei varredura de segredos nem de dependências: a mudança não traz dependência nem credencial.
