---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-papel-sem-bash-texto
commit: 8e5483a3259bb995a088268facde6ba26f4b7aad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-15
---
# QA: v049 papel sem Bash, texto (E1.2410, PR 1538)

- ci: 8e5483a3259bb995a088268facde6ba26f4b7aad verde
Lido do `gh pr checks 1538`: tudo verde (suítes 1 a 10, instalação, mutação das specs do diff, teto de pulados); só `bateria (espera parecer)` pendente, que espera este parecer.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E1.2394: cada agente sem Bash traz a regra da prova por arquivo | `test_cada_agente_traz_a_regra` | linha de item com os 5 termos | passou; falha na base |
| E1.2394: a linha só vale com os 5 termos | `test_sem_um_termo_a_linha_nao_vale` | tira cada termo | passou; falha na base |
| a regra vale porque o agente não tem Bash | `test_a_regra_vale_porque_o_agente_nao_tem_bash` | `tools:` sem Bash | passou; passa na base (guarda, não prova) |
| os dois agentes existem | `test_os_dois_agentes_existem` | arquivo ausente | passou; passa na base (guarda) |

## Vermelho antes do verde
`bin/forge-testes --vermelho 92464bcc7ec25e04f12fa0f110f086f86787ab8d --modulos test_papel_sem_bash_prova`:
```
vermelho: base=92464bcc7ec2 head=8e5483a3259b módulos=test_papel_sem_bash_prova (restrito por --modulos)
revertidos à base: agents/software-architect.md, agents/ux-designer.md, changelog.d/v049-papel-sem-bash-texto.md
test_cada_agente_traz_a_regra · H=ok · B=falha · prova (asserção)
test_sem_um_termo_a_linha_nao_vale · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=2; prova (asserção)=2
```
O teste que lê o texto caiu antes (2 provas); os outros 2 são guardas e não alegam prova.

## Mutantes M1 e M2
`bin/forge-mutante tests/mutantes/v049-papel-sem-bash-texto.json` recusou por carga: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado`. Vale o job do CI `mutação (specs do diff) (tests/mutantes/v049-papel-sem-bash-texto.json)`: pass no head. A lista confere com o diff: uma linha de guarda nova por agente (a linha `Sem Bash`), M1 e M2 a removem, cada um cai em `test_cada_agente_traz_a_regra`. `--cobertura --base` não listou condição Python mudada sem mutante (o diff é só texto e teste).

## Frases fixadas por teste
Conferi o texto removido ou reescrito dos dois agentes contra `tests/`: nenhum trecho de 5 palavras de linha removida aparece em teste e falta nos agentes. Rodados direto: `tests.test_forge.TextosAQ3Arquiteto`, `TextosAQ3Ux` e o módulo novo, 10 testes OK. As frases fixadas por `test_forge` (gatilhos_seguranca, "Toda proposta diz se afrouxa", scratchpad/passo 3, "frase literal do usuário", `lido`/`medido`, "confira com `Grep`", "Nenhuma demanda com interface") seguem literais no texto novo. Invariantes de `tests/config.json` para os dois agentes (`R-DISCOVERY`, "critério de reversão", "Por que o existente não basta", "ponto de compromisso") presentes. Nenhuma frase fixada se perdeu.

## Cenários e resultado real
Diff do PR: só texto de agentes, o teste, a spec de mutantes e o fragmento de changelog; sem código de produção. Sem acessibilidade nem E2E aplicáveis.

## Parecer
Aprovado no head 8e5483a3259bb995a088268facde6ba26f4b7aad.
