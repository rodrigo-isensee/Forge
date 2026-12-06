---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-limiar-decisao
commit: eaf3c3abdf4d65dcbb383b7afba38237f98e6601
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 (E1.750, PR 1266, folga de 4 GB do hook pesado)

## Critério → teste → resultado
Obrigação: a decisão do dono de 05/12 18:26 (opção 1c): espera com menos de 4 GB livres, carga medida como hoje (R-QA).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Folga é 4 GB | `LimiarDaDecisaoNoProc.test_a_folga_e_4_gb` | constante | passou (vermelho na base) |
| Abaixo de 4 GB espera (3,9 e 3,0) | `test_abaixo_de_4_gb_espera` | logo abaixo do limite | passou (vermelho na base) |
| 4,0 GB exatos admitem | `test_4_gb_exatos_admitem` | limite exato | passou |
| Piso do projeto maior que 4 vale | `test_piso_do_projeto_maior_que_4_gb_continua_valendo` | piso 5, 4,9 e 5,0 | passou |
| Carga como hoje (0,75 espera, 8,99 admite) | `test_a_carga_fica_como_hoje` | limite da carga | passou |
| Cgroup: 3,5 espera, 4,0 admite, load 99 do servidor não vale | `LimiarDaDecisaoNoCgroup.test_3_5_gb_livres_esperam_e_4_gb_admitem` | memory.max menos current | passou (vermelho na base) |
| Cgroup: aperto de CPU espera | `test_aperto_de_cpu_espera_com_memoria_sobrando` | estrangulamento | passou |
| Testes antigos ajustados à folga de 4 | `test_pesado_livre`, `test_agentes_medida_cgroup`, `test_maquina`, `test_forge_mutante_teto` | fronteiras de 3 para 4, piso 4 para 5 | passou |

Nenhum teste removido nem enfraquecido: as asserções foram deslocadas com a mesma forma (par admite/espera em cada fronteira, piso maior que a folga mantido, mínimo do teto de 3.0 para 4.0); nomes antigos mantidos por causa da catraca.

## Vermelho antes do verde
```
vermelho: base=b190a739d557 head=eaf3c3abdf4d módulos=test_hook_pesado_limiar_decisao (restrito por --modulos)
revertidos à base: changelog.d/v049-pesado-limiar-decisao.md, hooks/pesado.py
contagem: não prova (passa na base)=4; prova (asserção)=3
```
Os 4 que passam na base guardam o que não mudou (carga, limite exato 4,0 que a base também admite, piso 5, aperto de CPU); os 3 que provam cobrem a mudança.

## Mutação
`bin/forge-mutante --cobertura --base b190a739d557fcd84cfdfa4c70da955e064283e9` saiu rc=0 sem condição Python mudada: o diff de produção é só o valor da constante `FOLGA_GB`, sem linha de guarda nova, então não há spec de mutantes a declarar. Mutação manual em cópia, na constante, com os 5 módulos tocados (87 testes, verdes no head):
- `FOLGA_GB = 3.9`: 4 falhas (morreu).
- `FOLGA_GB = 4.1`: 8 falhas (morreu).

## CI
- ci: eaf3c3abdf4d65dcbb383b7afba38237f98e6601 pendente na leitura de `gh pr checks 1266` (bateria e instalação em andamento); ainda não é verde, e o merge confere o check-run `bateria` do mesmo sha (PARECER-LE-O-CI). Local: 87 testes dos módulos tocados, OK.

## Cenários e resultado real
Acessibilidade e E2E: n/a (hook interno, sem tela). Sem gatilho de segurança neste parecer; a segurança tem parecer próprio.
