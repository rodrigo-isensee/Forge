---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-gh-token-no-tmux (E1.2898, PR 1590, revalidação, delta desde 53b68cf3)

- ci: d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8 verde

`gh pr checks 1590` no head d5c82910 (run 50417540510, headSha conferido): tudo `pass` (suíte 10/10, instalação, teto de pulados, catraca e conferência, mutação das 3 specs do diff); `skipping` só nos jobs de push na develop; pendente só `bateria (espera parecer)`, que espera este parecer.

afrouxamento real: não. O delta soma controle (o aviso do GH_TOKEN descartado agora também sai no modo padrão com tmux, por um sinal 0/1 que atravessa o exec) e teste; nada sai de spec, de MAPA nem de invariante. A spec de mutantes de limpeza só teve o trecho `de`/`para` realinhado à linha nova, com o mesmo teste a matar.

## Delta testado (53b68cf3..d5c82910)
`scripts/jarvis-forge` (+4 -1), `tests/test_jarvis_forge_gh_token.py` (+1 teste), specs de mutantes de gh-token e de limpeza, e a parte da develop trazida pelo merge (fora do domínio deste pedido).

| Critério (delta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| aviso do token descartado também sai no tmux, sem o valor, e o claude só recebe o token do login | `test_gh_token_herdado_descartado_avisa_no_modo_padrao_com_tmux` | sinal só vale com a reentrada; ambiente limpo não avisa; sinal solto sem reentrada não vale | passou |
| o repasse de FORGE_LIMPEZA ao tmux segue ligado com o sinal novo na mesma linha | `test_dentro_do_tmux_o_opt_out_e_o_teto_chegam_a_sessao` (limpeza) | opt-out e teto no env da reentrada | passou |
| CA1 a CA9 e o delta anterior | os 12 testes do módulo gh-token | as da rodada anterior | passaram |

## Evidência
- Local: `python3 -m unittest tests.test_jarvis_forge_gh_token tests.test_jarvis_forge_limpeza`: 37 testes OK.
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_jarvis_forge_gh_token`: `contagem: não prova (passa na base)=2; prova (asserção)=11`; o teste novo prova (H=ok, B=falha); os 2 que não provam são os mesmos guardas negativos já aceitos (reanexação e estático), cobertos por mutação e revisão.
- Mutantes declarados: `bin/forge-mutante ... --base 53b68cf3` imprimiu `base=53b68cf3412a41d8867f452de8992a09220fc34f mb=53b68cf3412a41d8867f452de8992a09220fc34f rev=d5c8291028f5e8bb14a9dbd86ed7e9bdb63d53a8` e recusou a rodada: "o semáforo da máquina saiu 3 e a máquina está acima do teto (load1/nproc 1.00)"; nada rodou local. O CI rodou as specs do diff (`mutação (specs do diff)` das 3 specs: pass), incluindo o mutante novo do repasse do sinal.
- Mutantes à mão do QA sobre as 4 linhas novas, cada um contra o teste novo: sem a exigência de FORGE_ABERTURA_FEITA (o sinal solto passaria): morreu; teste de igualdade a 1 trocado por "não vazio": morreu; remover o sinal do env do exec: morreu; `unset FORGE_TOKEN_HERDADO` trocado por `true`: **sobreviveu** (A1).
- Janela de carga e acessibilidade: não se aplicam (sem E2E nem interface).

## Achados
- A1 (recomendado) scripts/jarvis-forge:25 · `unset FORGE_TOKEN_HERDADO` não tem teste nem mutante: sem ele o sinal 0/1 (nunca o token) vaza ao claude e aos filhos. Higiene sem efeito de segurança; vira teste (o stub do claude não vê a variável) ou equivalente aceito.
