---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-guarda-chuva-fica
commit: 5ba30c337a5b6a465efa9135ead98ab764d3501f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-23
---
# QA: v049, forge-fechar não leva o cartão guarda-chuva a Pronto (PR 1696, E1.3579)

Aprovado, sem achado. Afrouxamento real: não. O diff só faz o fechamento mover menos cartões; nenhum portão, check, parecer ou `tests/config.json` muda.

- ci: 5ba30c337a5b6a465efa9135ead98ab764d3501f verde

(`gh pr checks 1696`: todos concluídos em `pass` ou `skipping`; pendente só `bateria (espera parecer)`.)

## Critério → teste → resultado
Os critérios são os das etapas E1.3531 e E1.3576. Testes em `tests/test_fechar_move_cartao.py`.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Guarda-chuva não vai a Pronto (`--cartao`, corpo, `--limpar`) | `test_guarda_chuva_do_argumento_…`, `…_do_corpo_…`, `…_no_limpar_…` | três entradas do movimento | passou |
| A marca vale só no começo do título, em qualquer caixa | `…_em_outra_caixa_e_com_espaco_antes_segura`, `…_no_meio_do_titulo_…`, `…_so_na_obs_…` | meio do título, Obs. | passou |
| ID igual, não prefixo | `test_id_que_e_prefixo_de_outro_nao_herda_a_marca` | prefixo | passou |
| Coluna vinda do histórico | `test_guarda_chuva_com_coluna_no_historico_segura` | histórico | passou |
| Só o destino Pronto segura | `test_guarda_chuva_segue_indo_para_aguardando` | outro destino | passou |
| O guarda-chuva não para os demais cartões | `test_guarda_chuva_nao_segura_o_cartao_seguinte` | lista com 2 | passou |
| `--dry-run` decide como a execução | os quatro `test_dry_run_do_…` | guarda-chuva, já em Pronto, Aguardando | passou |
| Aviso sem texto do quadro | `test_controle_na_linha_do_guarda_chuva_nao_sai_no_aviso` | ESC, BEL, CSI de 8 bits | passou |

## Cenários e resultado real

### Ataques na base e no head (só quadro fictício em pasta temporária)
`forge-testes --vermelho 0e4dbca8f6aca0d32bc62d752d4567b9d335e97c --modulos test_fechar_move_cartao`, 43 testes, todos `ok` no head. Contagem: `não prova (passa na base)=33; prova (asserção)=10`. Os 10 que caem na base:
- `test_controle_na_linha_do_guarda_chuva_nao_sai_no_aviso`
- `test_dry_run_do_cartao_ja_em_pronto_nao_anuncia_o_movimento`
- `test_dry_run_do_guarda_chuva_avisa_e_nao_anuncia_o_movimento`
- `test_dry_run_do_limpar_com_guarda_chuva_avisa_e_nao_anuncia_o_movimento`
- `test_guarda_chuva_com_coluna_no_historico_segura`
- `test_guarda_chuva_do_argumento_nao_vai_para_pronto_e_avisa`
- `test_guarda_chuva_do_corpo_nao_vai_para_pronto_e_avisa`
- `test_guarda_chuva_em_outra_caixa_e_com_espaco_antes_segura`
- `test_guarda_chuva_nao_segura_o_cartao_seguinte`
- `test_guarda_chuva_no_limpar_nao_vai_para_pronto_e_avisa`

Os que passam na base são do comportamento que não pode mudar.

### Mutantes (log do CI, run 51445829723)
`base=37ccf12664039b93b6c6277cdcb0329751849520 mb=37ccf12664039b93b6c6277cdcb0329751849520 rev=cef140fdad621d782b8c28304ff74545e9ca5c6c` (merge do head revisado nessa base).

`tests/mutantes/v049-fechar-guarda-chuva-fica.json`: os 8 declarados `morreu` (linhas 1253, 1262, 1262, 1271, 1278, 1278, 1279 e 1314 de `bin/forge-fechar`).

`tests/mutantes/v049-fechar-guarda-chuva-fica-2.json`: os 6 declarados `morreu` (linhas 1271, 1277, 1279, 1280, 1288 e 2339).

Nenhum sobrevivente e nenhum sem veredito.

`forge-mutante --cobertura --base 0e4dbca8f…`: 14 linhas `coberta` e uma `texto sem mutante` (`bin/forge-fechar:2394`, a chamada do ensaio da branch). Troquei essa linha por `:` à mão numa cópia temporária: `test_dry_run_do_guarda_chuva_avisa_e_nao_anuncia_o_movimento` e `test_dry_run_descreve_o_destino_dado` caíram. A linha está protegida.

### O critério contra os cartões reais
`linha_do_cartao` e `guarda_chuva`, extraídas do head, aplicadas a uma cópia temporária do KANBAN.md do quadro (o `forge-fechar` não foi rodado contra ele):
- ficam os seis `SIMPLIFICA-*` (BRIEFS, CI, FECHAR, GERADOR-DE-BRIEF, HOOKS, MUTANTES);
- andam os quatro que só citam a palavra (`AQ-PROPOSTAS`, `BRIEF-CONFERENCIA-ARTEFATOS-DO-GERADOR`, `FECHAR-CARTAO-E-ROTULO-ERRADOS`, `FILA-APROVADA-2`).

### Bordas extras (quadro fictício)
| Entrada | Resultado |
|---|---|
| byte inválido em UTF-8 depois da marca | fica, com aviso |
| `$(…)`, crase e `*` no título | fica, sem expansão que altere o resultado |
| `--cartao` repetido | fica; o aviso sai duas vezes |
| título só `*` | anda |
| `**Guarda-chuva**`, espaço não separável antes, sem hífen | anda: fora do critério decidido (começa com "Guarda-chuva"); os quatro do quadro real que citam a palavra e andam não estão nessas formas |
| KANBAN.md com CRLF, ou `\|` no título | anda com `--de —`: o filtro de 7 células não reconhece a linha; é o filtro que já existia, que a entrega só moveu de função |

## O que não foi feito
Não rodei a suíte inteira nem a mutação completa aqui: a prova é a do CI do head. Sem teste de navegador ou acessibilidade: a entrega é de linha de comando.
