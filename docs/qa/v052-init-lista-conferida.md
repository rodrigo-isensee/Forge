---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-init-lista-conferida
commit: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, lista de destinos conferidos do forge-init (E900.218, PR 1770)

Aprovado. Diff só de teste, spec de mutantes e fragmento; `bin/` não muda.

- ci: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb verde
  Lido no `gh pr checks 1770` com a branch nesse head: verde fora `bateria (espera parecer)`, inclusive `mutação (specs do diff)` da spec do pedido. O run reiniciado pelos pareceres seguintes não foi esperado.

Afrouxamento real: não. O diff contra a base só acrescenta uma classe de teste, um import, a spec e o fragmento; nada é removido nem relaxado.

## Achados

- A1 (recomendado) tests/test_forge_atualizar_extra_marketplaces.py:510 · a falha mostra o destino sobrando, mas não diz o que fazer (listar com o nó e conferir no forge-init); a instrução está só na docstring da classe. Passar `msg=` no assert.
- A2 (recomendado) tests/test_forge_atualizar_extra_marketplaces.py:470 · o par destino e nó não é validado: destino novo listado com o nó de outro destino passa nos dois testes. Exigir que o nó seja o próprio destino ou uma pasta dele.
- A3 (recomendado) tests/test_forge_atualizar_extra_marketplaces.py:500 · só projeto novo e vazio é exercitado: destino criado apenas em projeto anterior ao `.forge/` passa sem entrar na lista.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.218: destino novo derruba o teste, nos dois modos | `test_o_criado_fora_do_modelo_e_a_lista_dos_destinos_conferidos` | arquivo e link; dentro e fora do projeto | passou (A3) |
| E900.218: destino listado é conferido antes de gravar | `test_cada_destino_da_lista_e_recusado_por_link_antes_de_gravar` | um link por nó da lista | passou (A2) |
| Falha diz o destino e o que fazer | sondas abaixo | n/a | parcial (A1) |
| Repetível, caminho com espaço e acento, HOME isolado | 5 rodadas | `TMPDIR` com espaço e acento | passou |
| Demais casos do módulo iguais | módulo inteiro, base e head | n/a | passou |

## Cenários e resultado real

Sondas em cópias descartáveis da árvore do head, com a classe nova:

| Sonda no `forge-init` | Resultado |
|---|---|
| sem mudança (controle) | passa |
| arquivo novo nos dois modos | cai nos dois modos: `'novo-0/.forge/novo'`, `'novo-1/.forge/novo'` |
| arquivo novo só num dos modos (cada um) | cai no modo certo |
| arquivo novo no HOME de teste ou no TMPDIR | cai |
| link novo | cai nos dois modos |
| destino novo na lista, com o próprio nó, sem conferência | o teste da recusa cai nos dois modos |
| destino novo na lista, com o nó de outro destino, sem conferência | passa (A2) |
| arquivo novo só em projeto antigo | passa (A3) |

Conferência removida, uma por vez, com as classes nova e `ForgeInitRecusaLink`:

| Conferência | Resultado |
|---|---|
| `.claude/settings.local.json` | cai (classe nova e a antiga) |
| `.forge/versao`, `.forge/run`, `.gitignore` | cai na classe nova |
| `.forge/config.json` | passa nas duas: é arquivo do modelo, fora do alcance desta lista; o caso é de `tests.test_forge.ForgeInit.test_config_por_link_e_recusada_com_sem_versionar`, que passa no head |

- Repetição: 5 de 5 rodadas com `OK`, sem pasta de teste sobrando. O teste monta o ambiente do zero, com `HOME` dentro da pasta temporária; o `forge-init` não criou `.forge-novo` no HOME real.
- Módulo inteiro: head 37 testes `OK`; base 35 testes `OK`; a diferença são os dois novos.
- Vermelho (`forge-testes --vermelho 26e2059e... --modulos test_forge_atualizar_extra_marketplaces`): `base=26e2059ebffc head=8852221543bb`, revertido à base só o fragmento, `não prova (passa na base)=37`, `nenhum teste prova a mudança`. É o esperado: o diff não muda código de produção, e a prova de que os testes novos caem é a das sondas e a dos mutantes.
- Mutantes: `forge-mutante` local não executou (CPU estrangulada no cgroup, duas tentativas); vale o check `mutação (specs do diff)` verde no CI. O diff não muda linha de guarda.
- Acessibilidade e E2E: não se aplicam.
