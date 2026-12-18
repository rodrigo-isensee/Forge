---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-gh-token-no-tmux
commit: 53b68cf3412a41d8867f452de8992a09220fc34f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-18
---
# QA: v049-gh-token-no-tmux (E1.2835, PR 1590, revalidação, delta desde 545a4f03)

- ci: 53b68cf3412a41d8867f452de8992a09220fc34f verde

`gh pr checks 1590` no head 53b68cf3 (run 50368663659): tudo `pass` (suíte 10/10, instalação, mutação das duas specs do diff, teto de pulados, catraca e conferência); `skipping` só nos jobs de push na develop; pendente só `bateria (espera parecer)`, que espera este parecer.

afrouxamento real: não. O delta só soma controle (aviso do GH_TOKEN descartado, pausa de 3 s, `[ -n "$repo" ]` antes do `gh api`, rc do `gh auth token` já checado) e testes; nada sai de spec, de MAPA nem de invariante.

A1 do parecer anterior (login com escape sem teste): fechado por `test_login_com_escape_sai_saneado_no_aviso_de_admin`.

## Delta testado (545a4f03..53b68cf3)
`scripts/jarvis-forge` (+14 -3), `README.md` (+1), `tests/test_jarvis_forge_gh_token.py` (+5 testes), spec de mutantes e fragmento de changelog.

| Critério (delta) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| saída no stdout com rc ≠ 0 não vale como token | `test_gh_com_saida_e_rc_diferente_de_zero_abre_sem_token` | rc de falha com saída | passou |
| origin sem URL não chama `gh api` com o token | `test_origin_sem_url_nao_chama_o_gh_api_e_avisa` | repo vazio | passou |
| login com escape/BEL sai só alfanumérico | `test_login_com_escape_sai_saneado_no_aviso_de_admin` | caractere de controle | passou |
| GH_TOKEN herdado descartado avisa sem o valor | `test_gh_token_herdado_descartado_avisa_sem_o_valor` | ambiente limpo não avisa | passou |
| pausa de 3 s só com terminal em stderr | `test_aviso_de_admin_pausa_so_com_terminal` | sem tty vs. pty | passou |

CA1 a CA9 da rodada anterior: os 7 testes seguem verdes (12 no módulo).

## Evidência
- Local: `python3 -m unittest tests.test_jarvis_forge_gh_token`: 12 testes OK (5,6 s).
- Vermelho antes do verde: `bin/forge-testes --vermelho origin/develop --modulos test_jarvis_forge_gh_token`: `contagem: não prova (passa na base)=2; prova (asserção)=10`; os 5 novos provam; os 2 que não provam são os mesmos guardas negativos da rodada anterior (reanexação e estático), cobertos por mutação e revisão.
- Mutantes: `bin/forge-mutante tests/mutantes/v049-gh-token-no-tmux.json --base 545a4f03` imprimiu `base=545a4f036c0d51422b422ece87a0ad99264aeab5 mb=545a4f036c0d51422b422ece87a0ad99264aeab5 rev=53b68cf3412a41d8867f452de8992a09220fc34f` e depois recusou a rodada: "o semáforo da máquina saiu 3 e a máquina está acima do teto (load1/nproc 1.00)"; nada rodou localmente, e o CI rodou a spec (`mutação (specs do diff)`, pass). À mão, 4 mutantes do QA no delta, todos mortos (testes FAILED): saneação do login `tr -cd` trocada por `cat`; `[ -n "$repo" ] &&` removido; `[ -t 2 ]` trocado por `true`; detecção do token herdado zerada.
- Janela de carga e acessibilidade: não se aplicam (sem E2E nem interface).
