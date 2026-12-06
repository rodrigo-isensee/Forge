---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-registro
commit: 1074daa118bf3555dbd197e2d2c035c6b73046af
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049-hook-prazo-registro (E1.520, PR 1220)

Escopo: `181afe19..1074daa1` (3 commits): testes do registro do prazo vencido em `tests/test_pr_hook_prazo.py`, o fragmento `changelog.d/v049-hook-prazo-registro.md` e o trecho do dono em `hooks/_comum.py` (arquivo travado, commit 1074daa1). O diff do trecho é idêntico, linha a linha, a `docs/arquitetura/v049-trecho-1220.patch` da E1.471 (os 3 desvios do esboço explicados lá).

- ci: 1074daa118bf3555dbd197e2d2c035c6b73046af verde
- detalhe: workflow CI, run 47533336887, success no head revisado; a Catraca do mesmo head (run 47533336862) está vermelha por R-QA (guardas de `hooks/_comum.py:2759` e `:2772` sem mutante declarado), achado A1 do code review, fora do domínio de segurança. Teste afetado rodado na cópia própria: 36 testes OK.

## Gatilhos
Gatilhos: controle do Forge mudado (hook em arquivo travado, `hooks/_comum.py`).

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. **Afrouxa: não.** Nenhuma regra com ID afrouxada e nada removido calado; o trecho só acrescenta registro.

- **A decisão não muda.** No prazo vencido, `recusa` se decide em `hooks/_comum.py:2984`, antes de `hook.medir = True` (`:2987`) e do registro; o registro roda sob o próprio vigia (`registrar_sob_vigia`) e engole `PrazoVencido` e `Exception`, como antes. No erro interno, `falhar_fechado` decide por `marcado` e `sessao_vigiada` (`hooks/_comum.py:267`), que leem a raiz declarada e a pasta corrente, nunca `hook.raiz`.
- **Recuo da raiz do registro** (`hooks/_comum.py:2759`): só vale quando nem `hook.raiz` nem a pasta corrente dão projeto; vai para `raiz_de_estado(CLAUDE_PROJECT_DIR)`, que só aceita projeto ou clone do Forge. A variável é definida pelo Claude Code no processo do hook: o Bash da sessão não a muda (`raiz_declarada`), então ninguém de dentro da sessão escolhe a pasta onde o `erros.log` é gravado. O efeito colateral (`self.raiz` fixado) não chega a nenhuma decisão: os hooks que chamam `registrar_erro` no meio do fluxo usam a raiz local, e no `executar` o registro é o último passo antes de `falhar_fechado` ou `bloquear`, que não leem `hook.raiz`.
- **Conteúdo da linha** (`hooks/_comum.py:2772`): `passo=` só leva constantes internas ("inicio", "carga", "marcador", "decisao") e `medida_da_maquina` (`:2868`) só números do sistema (carga de 1 min, núcleos da afinidade, CPU do processo), com `?` na leitura que falha. Nada da entrada da ferramenta entra: sem injeção de linha no log nem vazamento de comando ou segredo. As três leituras são chamadas baratas do sistema, sob o vigia do registro; a que estoura o vigia só perde a linha.
- `hook.medir` nunca volta a `False`, mas depois do registro do prazo vencido o processo só recusa (`bloquear`) ou sai: sem segunda linha medida, sem caminho de ataque.
- Testes novos: pasta temporária com limpeza (`addCleanup`), ambiente sem `FORGE_GUARDA_ABERTA` e `CLAUDE_PROJECT_DIR` só no `mock`; nenhuma escrita fora da pasta temporária.

## Riscos aceitos e ferramentas
Sem risco aceito. Varreduras de segredo, SAST e workflows não estão no PATH desta estação (lacuna registrada; elas rodam no CI); revisão estática manual do diff inteiro.
