---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-copia-instalar-subpasta
commit: 27a1f306ced843b64a8d5afca66a183152412791
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2378, PR 1531, revalidação da volta E1.2373)

Aprovado sobre o `commit:` acima. Escopo incremental: só o delta da volta E1.2373 (o `npm ci --ignore-scripts` da stack node-react, a sonda S1 da segurança virada em teste e o mutante da flag). A primeira passada (aprovada em `32ec4ad8`) segue valendo para o resto.

- ci: 27a1f306ced843b64a8d5afca66a183152412791 verde

O run do `Revisar-sha` terminou verde: CI, Catraca e Obsoletas com `success`. O head `b07a95e3` (que soma só o parecer do review) está verde fora de `bateria (pareceres)`, `bateria` e `catraca`, que esperam os pareceres, com a suíte 1 a 10, as seis specs de mutação do diff, a instalação 3.14 e o teto de pulados.

## Delta lido
`forge-check parecer delta` lista, no domínio do QA: `stacks/node-react/instalar.json`, `stacks/node-react/pronto.md`, `docs/adr/0001-nucleo-neutro-e-pacotes-de-stack.md`, `changelog.d/`, `tests/test_forge_copia.py` e as specs `tests/mutantes/v049-copia-instalar-subpasta-2.json` e `-4.json`. A prosa de `pronto.md` e da ADR é do domínio do review e não a reabro.

## Critério → teste → resultado
| Obrigação | Teste (`tests/test_forge_copia.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| `npm ci` da cópia não roda script de instalação de dependência (sonda S1 da segurança) | `Subpasta.test_package_lock_em_subpasta_instala_sem_rodar_script_de_dependencia` | dependência local com `postinstall` que grava `$MARCA`; sem rede; instala na subpasta e a marca não nasce | passou; vermelho na base |
| a spec do node-react carrega a flag | `Subpasta.test_node_react_instala_o_package_lock_com_npm_ci` | `por_lockfile` exato | passou; vermelho na base |
| toda stack com `npm ci` leva `--ignore-scripts` | `Instalar.test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile` | modo congelado; flag obrigatória | passou; vermelho na base |

O teste da sonda não ficou pulado: `npm` e `node` existem na máquina, e a asserção de que `web/node_modules/dep` existe exige que o `npm ci` tenha de fato executado.

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 32ec4ad8 --modulos test_forge_copia` (rc=0), base = head aprovado antes da volta.

```
vermelho: base=32ec4ad82ae0 head=b07a95e34dee módulos=test_forge_copia (restrito por --modulos)
tests.test_forge_copia.Instalar.test_todo_instalar_json_usa_modo_congelado_ou_hash_e_detecta_o_lockfile · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.Subpasta.test_node_react_instala_o_package_lock_com_npm_ci · H=ok · B=falha · prova (asserção)
tests.test_forge_copia.Subpasta.test_package_lock_em_subpasta_instala_sem_rodar_script_de_dependencia · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=167; prova (asserção)=3
```
Os três testes do delta caem na base e passam no head. Os 167 que passam na base são herdados do C5 já aprovado.

## Mutação do delta
Comando: `bin/forge-mutante tests/mutantes/v049-copia-instalar-subpasta-4.json --base 32ec4ad8` (rc=0).
```
base=32ec4ad82ae0592bd117ea58960cefbd2da4e2bc mb=32ec4ad82ae0592bd117ea58960cefbd2da4e2bc rev=b07a95e34dee80dc806f28f1531fa7ddb569994f
apoio de teste no diff: tests/test_forge_copia.py · todos os mutantes entram
forge-mutante: pedido=v049-copia-instalar-subpasta-4 rev=b07a95e34dee spec=2fa62c6a44b908dc8c5c44f7015ecc448985db619dd2cc864e652b40a6290543
morreu · stacks/node-react/instalar.json:1
```
O único mutante novo (tirar a flag de `npm ci`) morreu. A linha de guarda mudada no diff (`instalar.json:1`) tem mutante declarado. A spec `-2` (troca de `npm ci` por `npm install`) foi realinhada ao novo texto e passou no job de mutação do CI, que cobre as seis specs. O semáforo do sandbox estava indisponível e o `forge-mutante` rodou sem a vez da trava, porque a máquina tinha folga (load1/nproc 0.00).

## Janela de carga
Cgroup `cpu.stat` (sem `cpu.pressure` legível). Início da rodada: `nr_periods 1111185` (`nr_throttled` não lido). Fim: `nr_periods 1112698`, `nr_throttled 400677`. A rodada é de correção, sem medida de velocidade nem E2E; a carga não entra no veredito.

## Parecer
Aprovado. O delta da volta fecha a sonda S1 com teste de comportamento visto vermelho antes do verde, o mutante da flag morreu e o CI do `Revisar-sha` está verde. Sem achado de QA e sem bug em `docs/qa/bugs/`.
