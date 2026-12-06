---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-porcelain
commit: ca81313db045221924c8a412f2922e6bc4526082
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049-atualizar-porcelain (E1.717, PR 1280, FORGE-ATUALIZAR-STATUS-PORCELAIN-PARSE)

- ci: ca81313db045221924c8a412f2922e6bc4526082 verde

`gh pr checks 1280` no head: todos os checks em `pass` (suítes 1 a 10, instalação, catraca (conferência), verificações longas, teto de pulados), os da develop em `skipping`; só `bateria (espera parecer)` pendente, que espera este parecer. Sem especificação de UX; a obrigação é a regra FORGE-ATUALIZAR-STATUS-PORCELAIN-PARSE (cabeçalho do teste e `changelog.d`).

## Achados
- A1 (recomendado) bin/forge-atualizar:60 · o ramo "C" (cópia) de `{"R","C"}` não tem teste nem mutante: trocar por `{"R"}` sobrevive. Verifiquei à mão que com `status.renames=copies` o código acerta; falta teste fixando.

## Critério → teste → resultado
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| renomeado sai pelo nome novo, sem `velho -> novo` | `NaoSalvas.test_renomeado_e_nome_com_espaco_ou_aspas_saem_com_o_nome_exato` | renomeação (2 nomes por entrada com -z) | passou |
| nome com espaço ou aspas sem aspas nem barra | mesmo teste | caractere especial no nome | passou |
| contagem `(3 arquivo(s))` e nenhuma chamada ao `claude` | mesmo teste | n/a | passou |
| não regride a lista e o corte de vinte | `NaoSalvas.test_lista_os_arquivos_e_diz_o_que_fazer`, `test_mais_de_vinte_mostra_vinte_e_conta_o_resto` | máximo (20) | passou |

## Vermelho antes do verde
`FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 3f1c3735 --modulos test_atualizar_tropecos` (rc 0):
```
vermelho: base=3f1c3735f72f head=ca81313db045 módulos=test_atualizar_tropecos (restrito por --modulos)
revertidos à base: bin/forge-atualizar, changelog.d/v049-atualizar-porcelain.md
tests.test_atualizar_tropecos.NaoSalvas.test_renomeado_e_nome_com_espaco_ou_aspas_saem_com_o_nome_exato · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=7; prova (asserção)=1
```
O teste novo cai na base e passa no head; os 7 outros já passavam na base (esperado).

## Mutantes
`FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-atualizar-porcelain.json --processos 1`:
```
forge-mutante: pedido=v049-atualizar-porcelain rev=ca81313db045 spec=a174ce2b79470c52bab2f9aeeffa2956849b356d3499fe277bb40d91b06a8566
M1 · morreu · bin/forge-atualizar:57
M2 · morreu · bin/forge-atualizar:60
```
A lista cobre as duas linhas de guarda mudadas (entrada vazia; origem do renomeado). Sem sobrevivente na spec; o ramo "C" é o A1.

## Bordas (sonda manual, repositório descartável em `$TMPDIR`)
Rodei `mudancas_nao_salvas` contra um repositório com: renomeado para nome que começa com espaço, nome com quebra de linha, nome com espaço duplo, acento, intent-to-add e modificado na coluna do trabalho. Saída: `[' lead.txt', 'c.txt', 'c2.txt', 'm  odif.txt', 'qu\nebra.txt', 'é.txt']`, igual ao que o `-z` entrega. Com `status.renames=copies` (entrada `C`), a origem `c.txt` é pulada e a lista fica certa. Submódulo: sem submódulo no ambiente, não provado (a entrada tem o mesmo formato `XY nome`). Cópia, quebra de linha e espaço inicial só foram vistos na sonda, não fixados em teste (A1 cobre a cópia; os outros dois passam pelo mesmo `entrada[3:]`, sem ramo próprio).
