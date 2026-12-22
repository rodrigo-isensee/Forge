---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-versao-leitor-estrito
commit: 2ca664dc94ad2d93b7424e765e2907428310df70
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-22
---
# QA: v049 (E1.3386), PR 1661, leitor estrito da sessão em curso (PR-1e1)

Escopo: diff `11c37902..2ca664dc`. Código em `bin/forge-check` (só acréscimo) e uma linha do mapa em `bin/forge-testes`. Especificação: desenho `desenho-versao-patch-2112.md` do controle, §1 item 4, §3, §4 (PR-1e1) e §6.

- ci: 2ca664dc94ad2d93b7424e765e2907428310df70 verde
  Run 51112041684: suíte 1 a 10, verificações longas, passos, instalação, teto de pulados e as 6 specs de mutação verdes; vermelhos só `bateria` e `bateria (pareceres)`.

Este parecer cobre o QA. A segurança publicou `reprovado` no mesmo commit (`docs/security/v049-versao-leitor-estrito.md`, A1 bloqueante) e o PR não entra enquanto isso valer.

## Achados
- A1 (recomendado) tests/test_forge_check_sessao_em_curso.py:27 · nenhum teste liga o escritor do doutor ao leitor: `abertura` e cache são escritos à mão; se o formato do doutor mudar, a suíte segue verde e a prova vira sempre False. Hoje os dois batem (sonda). Cobrir no PR-1e2.

## Critério → teste → resultado
Testes de `tests/test_forge_check_sessao_em_curso.py`, salvo o que diz outra coisa.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| §6 forjado: registros gravados pelo agente | `tests/test_sandbox_controle.py` (bubblewrap, `denyWrite` do modelo com o patch do dono) | escrita pelo Bash em `abertura` e `versao-nova` | passou no CI |
| §6 forjado: settings sem `enabled`, `allowUnsandboxedCommands: false` ou as duas entradas | `Forjado.test_settings_sem_a_barreira` | ausente, tipo errado, uma entrada só | passou |
| §1 item 4: `settings.local.json` não desfaz | `Forjado.test_settings_local_que_afrouxa`, `test_settings_local_link_ou_pasta` | null, ilegível, link quebrado | passou |
| V1.1f: marca e cache do dia, sem herança | `Forjado.test_cache_forjado_ou_herdado` | `consulta`, `falhou_em`, ontem, amanhã | passou |
| §6 em-curso: ausente, 0 byte, `null`, mais de 4 KiB | `EmCurso.test_abertura_fora_da_forma`; `Legitimo.test_registro_no_teto_de_4096_bytes` | 4096 vale, 4097 não | passou |
| §6 em-curso: link, pasta, fila | `EmCurso.test_registro_link_pasta_ou_fila`, `test_pasta_que_e_link` | registro e pasta | passou |
| §6 em-curso: versionada, só na worktree | `EmCurso.test_registro_versionado`, `test_so_na_worktree`, `test_git_que_nao_responde` | rc do git diferente de 1 | passou |
| §6 em-curso: outra versão ou aberta depois da versão vista | `EmCurso.test_versoes_da_abertura`, `test_copia_em_uso_ja_na_ultima`, `test_copia_em_uso_sem_versao_estrita` | vista igual ou acima | passou |
| §6 em-curso: doutor desligado | `EmCurso.test_doutor_desligado` | `hooks_desligados` fora da forma | passou |
| §6 prazo: futuro, anterior a `em`, fora da forma, 2 dias ou mais | `Prazo.test_atras_desde_fora_da_forma_ou_do_intervalo`, `test_em_fora_da_forma`, `test_prazo_nao_vem_do_projeto` | 0 e 1 dia valem, 2 não | passou |
| §3: `FORGE_HOJE` e `TZ` não movem o prazo | `Prazo.test_forge_hoje_no_ambiente_nao_segura_o_prazo`, `test_tz_no_ambiente_nao_segura_o_prazo`, `test_relogio_do_sistema_em_utc` | fusos de +14 h e -12 h | passou |
| §4: sem chamador, a guarda bloqueia como antes | `SemChamador.test_a_guarda_nao_chama_a_prova` | estado `atrasada`, nível `bloqueio` | passou |

## Cenários e resultado real
- **Testes:** `python3 -m unittest tests.test_forge_check_sessao_em_curso` dá `Ran 30 tests`, `OK`. O mesmo com `TZ=XXX-14 FORGE_HOJE=2000-01-01 FORGE_VERIFICAR_VERSAO=0 LANG=C FORGE_VERSAO=9.9.9` no ambiente: `Ran 30 tests`, `OK`.
- **Relógio e ambiente:** cada teste limpa o ambiente e fixa `TZ=UTC`; o relógio do prazo entra por troca de `agora_utc`. Só `test_relogio_do_sistema_em_utc` lê o relógio real, com folga de 60 s. `SemChamador` usa data fixa no cache, e `ler_o_cache` não lê data.
- **Guarda igual:** comparação da árvore sintática de `bin/forge-check` entre `11c37902` e `2ca664dc`: nenhum nó da base sumiu ou mudou, 11 novos, nenhuma função redefinida. `prova_de_sessao_em_curso` só aparece na própria definição em `bin/`, `hooks/`, `scripts/` e `.githooks/`.
- **Escritor real contra o leitor (sonda):** `gravar_abertura`, `aviso_de_versao_nova` (rede fingida) e `marcar_atras_desde` sobre o projeto do teste: prova True; antes do Stop, False; com `{}` e `null` do `preparar_controle`, False.
- **Condição 6 além do desenho (sonda):** `failIfUnavailable` falso ou ausente e `excludedCommands: ["python3 *"]` no local dão True. É o A1 da segurança e o A1 do review; não repito como achado.
- **Projeto novo:** o modelo (`templates/projeto/.claude/settings.json`) ainda não nega os dois registros, que esperam o patch `docs/engineering/v049-trecho-deny-write.patch`. Sem ele a prova dá False (falha fechada).

## Vermelho antes do verde
`bin/forge-testes --vermelho 11c379027921fa8bb91daaf76248e8dc2b26c26b --modulos test_forge_check_sessao_em_curso`, rc=0:

```
vermelho: base=11c379027921 head=8a93baca6331 módulos=test_forge_check_sessao_em_curso (restrito por --modulos)
revertidos à base: bin/forge-check, bin/forge-testes, changelog.d/v049-versao-leitor-estrito.md, docs/reviews/v049-versao-leitor-estrito.md
tests.test_forge_check_sessao_em_curso.SemChamador.test_a_guarda_nao_chama_a_prova · H=ok · B=erro · prova (API ausente)
contagem: prova (API ausente)=30
```

O head `8a93baca` é o `2ca664dc` mais o parecer de review. Como a função não existe na base, este vermelho só prova a ausência dela; quem prova cada guarda são os mutantes.

## Mutantes
- `bin/forge-mutante --cobertura --base 11c379027921fa8bb91daaf76248e8dc2b26c26b`, rc=0: as linhas de guarda mudadas saem `coberta`.
- `bin/forge-mutante --conferir --base` (mesma base), rc=0: `conferidas: o trecho de cada spec do diff está no lugar`.
- Execução pelo CI (run 51112041684, merge `645fbc02d` do `2ca664dc` na develop), sem rodada local: 48 de 48 `morreu`, 8 por spec, nas 6 specs `tests/mutantes/v049-versao-leitor-estrito*.json`; nenhum sobrevivente nem sem veredito.
