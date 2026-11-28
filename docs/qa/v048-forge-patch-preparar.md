---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 4a8e57f20cb1a245327bafe4c67955374c2076e3
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-28
---
# QA: forge-patch preparar (corte C1, E13.54), volta 1

Delta 8481ef06..4a8e57f2 (volta 1; a 1.ª rodada reprovou por A1 guarda C-1, A2 citação de README.md e A3 mutantes por erro).

- ci: 4a8e57f20cb1a245327bafe4c67955374c2076e3 verde
- leitura do CI (`gh pr checks`): suíte python 3.12 partes 1 a 5, bateria passos, python 3.14, verificações longas, instalação, catraca e catraca (conferência) em pass; fora `bateria (pareceres)`, que espera o parecer).

## Critério → teste → resultado
Sem especificação de UX; as obrigações são os achados da volta 1 e as guardas do diff.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 segurança: cópia só de sessão registrada (worktree ou mesmo origin) | Copia.test_repositorio_qualquer_nas_raizes_recusa, test_clone_com_o_mesmo_origin_passa (M25, M26) | repositório alheio, origin vazio, `/` e `.git` finais | passou |
| A2 segurança: nome com `~` no começo | Patch.test_arquivo_livre_com_til_no_comeco_recusa (M27) | `~` inicial | passou |
| A3 segurança: cópia e motivo com controle | Copia.test_copia_com_quebra_de_linha_recusa, Ficha.test_motivo_com_controle_recusa (M32, M33) | `\n` na cópia e no motivo | passou |
| Guarda C-1 só aceita bin/forge_patch.py | test_hooks.EscritaPublica.test_nenhum_hook_nem_script_usa_a_funcao | chamada fora da lista | passou |
| README.md fora da fixture | Patch.test_arquivo_livre_recusa, Copia.test_arvore_suja_recusa (notas.txt); test_reval_delta | citação | passou |
| Operandos: controle e parte vazia no nome, política ilegível, caminho não verificável | Patch.test_nome_com_controle_ou_parte_vazia_recusa, test_politica_ilegivel_ou_caminho_nao_verificavel_recusa (M28 a M31) | NAO_CONFERIDA, NAO_VERIFICAVEL, `.`, `..` | passou |
| Exceção escapando do main vira falha (A3 do QA) | Base.preparar com self.fail | rc 1 e saída vazia | passou |

## Cenários e resultado real
- Local, cópia de revisão no head: `python3 -m unittest tests.test_forge_patch tests.test_hooks.EscritaPublica tests.test_reval_delta`: 52 testes, OK.
- Mutantes (5 specs, 33 mutantes, `--processos 3`), saída 0, M1 a M33 todos `morreu`, nenhum com `(erro)`:
```
forge-mutante: pedido=v048-forge-patch-preparar rev=4a8e57f20cb1 (5 specs)
M1 · morreu · bin/forge_patch.py:67 ... M11 · morreu · bin/forge_patch.py:98 ... M21 · morreu · bin/forge_patch.py:139 ... M33 · morreu · bin/forge_patch.py:110
```
- `forge-mutante --cobertura --base 9479650b4b82`: toda linha de guarda do diff `coberta`; nenhuma `não coberto`.

## Vermelho antes do verde
`bin/forge-testes --vermelho 8481ef0666bca6b664e12e205d6e6ba0cc135c2c --modulos test_forge_patch` (delta da volta): `prova (asserção)=5` (til, repositório qualquer, clone com origin, cópia com quebra de linha, motivo com controle); `não prova (passa na base)=28`. Os testes de M28 a M31 passam na base de propósito: a guarda já existia e quem a prova é o mutante, que morre.
