---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-esperar-nome-falta-parecer
commit: 3b8e075742a92d3cbba3f14915fa8c231279ba45
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-26
---
# QA: os dois laços do PR e os nomes de espera (v052 E900.382, PR 1790)

- ci: 3b8e075742a92d3cbba3f14915fa8c231279ba45 verde

Todos os checks do head terminaram verdes ou pulados antes de os outros pareceres reiniciarem a rodada, com o agregador no nome `bateria (suíte verde, falta parecer)`, a `catraca` verde e o job `mutação (specs do diff)` da spec do pedido verde.

Afrouxamento real: não. O laço só espera e relata; o que libera a junção não muda. Ele passa a sair com `fim=checks:3` também nos dois agregadores, que só levam esse nome com os jobs de que dependem em `success`, e para os nomes da `bateria` fica mais estrito que a develop (nome exato).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Os dois laços saem quando só restam nomes de espera | `test_so_parecer_ou_rotulo_pendente_encerra_o_laco` e sonda | cada nome sozinho e todos juntos | passou |
| Seguram com teste pendente | `test_check_pendente_de_verdade_segura_o_laco_mesmo_com_falha` e sonda | pendente real junto de falha e de espera | passou |
| Com vermelho e só espera pendente, saem com `fim=checks:1`; nunca verde | os dois testes acima e sonda | falha junto de espera; agregador reprovado | passou |
| Nome parecido segura | `test_nome_parecido_com_o_de_espera_segura_o_laco` e sonda | prefixo, sufixo, texto trocado | passou |
| Só espera, sem nenhum `pass`, segue pendente | `test_so_a_espera_na_lista_ainda_e_pendente` e sonda | lista sem check concluído | passou |
| Os nomes são os do workflow | `test_os_nomes_de_espera_sao_os_do_workflow` | quatro nomes do `espera.yml` | passou |

## Cenários e resultado real
- `tests.test_esperar_estado` e `tests.test_espera_amarela`: `Ran 53 tests`, `OK`.
- Sonda com o `gh` falso do módulo, nos dois laços (com teto, sem teto): só o agregador da `bateria` ou o da `catraca`, `fim=checks:3`; agregador com teste pendente, continua; agregador com vermelho, `fim=checks:1`; vermelho com pendente real, continua; agregador reprovado, `fim=checks:1`; só os dois agregadores sem `pass`, `bateria (fora de PR)` ou nome parecido pendente, continua.
- Vermelho antes do verde, saída filtrada (as demais 31 linhas são `não prova (passa na base)`):

```
vermelho: base=bf9f6ddcc2a2 head=5f959661ae48 módulos=test_esperar_estado (restrito por --modulos)
revertidos à base: changelog.d/v052-esperar-nome-falta-parecer.md, docs/reviews/v052-esperar-nome-falta-parecer.md, docs/security/v052-esperar-nome-falta-parecer.md, skills/esperar-estado/SKILL.md, skills/esperar-estado/envio-longo.md
mantidos no HEAD: tests/mutantes/v052-esperar-nome-falta-parecer.json, tests/test_esperar_estado.py
tests.test_esperar_estado.LacoDoPr.test_nome_parecido_com_o_de_espera_segura_o_laco · H=ok · B=falha · prova (asserção)
tests.test_esperar_estado.LacoDoPr.test_so_parecer_ou_rotulo_pendente_encerra_o_laco · H=ok · B=falha · prova (asserção)
```

(`head` é o head revisado mais os commits de parecer do review e da segurança.)

## Mutantes
- A prova dos oito mutantes declarados é o check `mutação (specs do diff) (tests/mutantes/v052-esperar-nome-falta-parecer.json)`, `pass` no head; o job roda o `forge-mutante` com `--base HEAD^1` e reprova com sobrevivente.
- Na cópia local não rodaram: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: CPU estrangulada no cgroup. Nada foi executado`. Seis mutantes a mais, que o QA escreveu, também não rodaram e não contam como prova.
- Cobertura por leitura do diff: as duas linhas de guarda mudadas (uma por laço) têm mutante. No laço com teto, há mutante para cada âncora e para cada nome de agregador; no laço sem teto, só para a volta ao padrão antigo e para o prefixo solto. As âncoras dele são exercidas pelos mesmos testes, que rodam os dois laços.
