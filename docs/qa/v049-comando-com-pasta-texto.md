---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-comando-com-pasta-texto
commit: 4dcb3388e6747f6ac50098911014c62b1752d227
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 (E1.2403, PR 1537, corte C09)

Aprovado sobre o `commit:` acima. O diff é só texto (um item novo em `skills/checagem-do-brief/por-tema.md`), o teste que o lê, a spec de mutantes e o fragmento do changelog (E1.2395). Nada de código de produção.

- ci: 4dcb3388e6747f6ac50098911014c62b1752d227 verde

`gh pr checks 1537` no head `4dcb3388`: suíte 1 a 10, instalação 3.14, `mutação (specs do diff) (tests/mutantes/v049-comando-com-pasta-texto.json)`, teto de pulados, `catraca (conferência)` e as demais com `pass`. Só `bateria (espera parecer)` fica pendente, à espera deste parecer.

## Critério → teste → resultado
| Obrigação | Teste (`tests/test_brief_comando_com_pasta.py`) | Fronteira protegida | Resultado |
|---|---|---|---|
| a skill diz que o diretório volta ao início a cada chamada e que `cd` em chamada separada não vale | `RegraComandoComAPasta.test_skill_traz_a_regra_com_todos_os_termos` | os 7 termos na mesma linha de item; sem um, não vale | passou; vermelho na base |
| o comando leva a pasta no próprio comando: `-C <cópia>` ou `cd <cópia> && <comando>` na mesma linha | o mesmo teste | CP1 (some `-C`) e CP2 (some "na mesma linha") | passou; mortos |
| a linha só vale com todos os termos | `test_sem_um_termo_a_linha_nao_vale` | tira cada termo, um por vez | passou; vermelho na base |

## Vermelho antes do verde
Comando: `bin/forge-testes --vermelho 92464bcc7ec25e04f12fa0f110f086f86787ab8d --modulos test_brief_comando_com_pasta` (rc=0).
```
vermelho: base=92464bcc7ec2 head=4dcb3388e674 módulos=test_brief_comando_com_pasta (restrito por --modulos)
revertidos à base: changelog.d/v049-comando-com-pasta-texto.md, skills/checagem-do-brief/por-tema.md
mantidos no HEAD: tests/mutantes/v049-comando-com-pasta-texto.json, tests/test_brief_comando_com_pasta.py
tests.test_brief_comando_com_pasta.RegraComandoComAPasta.test_sem_um_termo_a_linha_nao_vale · H=ok · B=falha · prova (asserção)
tests.test_brief_comando_com_pasta.RegraComandoComAPasta.test_skill_traz_a_regra_com_todos_os_termos · H=ok · B=falha · prova (asserção)
contagem: prova (asserção)=2
```
Os dois testes caem na base (sem o texto) e passam no head.

## Mutação (CP1 e CP2)
`bin/forge-mutante tests/mutantes/v049-comando-com-pasta-texto.json` não rodou à mão: saiu com "o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00" (duas tentativas, nada executado). Cobertura da lista contra o diff: `bin/forge-mutante --cobertura --base 92464bcc` não aponta condição Python sem mutante (o diff não tem código). Para não deixar sem prova, apliquei as duas trocas da spec (`de`/`para` exatos, cada um com uma ocorrência no arquivo) numa cópia descartável com o teste do head e rodei o módulo:
```
CP1 rc=1 FAIL test_sem_um_termo_a_linha_nao_vale; FAIL test_skill_traz_a_regra_com_todos_os_termos
CP2 rc=1 FAIL test_sem_um_termo_a_linha_nao_vale; FAIL test_skill_traz_a_regra_com_todos_os_termos
```
CP1 e CP2 morrem (o teste declarado na spec cai nos dois). O check `mutação (specs do diff)` do CI, no mesmo head, passou com a spec; é a evidência da ferramenta.

## Janela de carga
Sem E2E nem medida de velocidade; a carga não entra no veredito. O bloqueio do semáforo (load1/nproc 1.00) afetou só a rodada local da ferramenta de mutantes, coberta pelo CI.
