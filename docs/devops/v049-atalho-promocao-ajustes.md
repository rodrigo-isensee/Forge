---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promocao-ajustes
commit: 77d5a30e9e2e644f16d5464091ea13a873174b53
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-26
---
# Review de devops: v049-atalho-promocao-ajustes (E1.4014, PR 1823, corte K4)

- ci: 77d5a30e9e2e644f16d5464091ea13a873174b53 verde

## Detalhes
Aprovado: o PR 1823 pode rodar nas máquinas dos projetos. Sem achados novos.

| Pergunta | Resultado | Evidência |
|---|---|---|
| A2 do PR 1820 (registro sem data nem duração) | **fechado**: cada passada grava data, teto, segundos e código, e ficam as 20 últimas | `scripts/jarvis:225-229`; `test_registro_guarda_data_e_duracao_das_20_ultimas_passadas` e `test_teto_estourado_no_fechar_corta_e_nao_muda_o_codigo` |
| 60 s bastam para cerca de 490 MB | **sim** na medida abaixo: a pior passada a frio levou 31 s, folga de cerca de 2 vezes | seção Medida |
| Teto do laço e do fechar | 60 s no laço; o fechar segue com o que sobra de `FORGE_LIMPEZA_TETO` | `scripts/jarvis:187` e `:239` |
| Crescimento do registro | não cresce: 19 linhas antigas, a saída atual e a linha nova | `scripts/jarvis:226-229` |

- **Limites do registro.** A passada morta pelo fechar da sessão não deixa linha; o histórico anterior fica. O código 124, que o critério de reversão lê, aparece na linha do teto.
- **Se o teto não bastar.** A passada cortada recomeça a conferência do zero, e só o fechar pode promover a espera. Com o dobro do tamanho e cache frio, a medida indica que 60 s podem faltar: é o `rc=124` seguido no registro, já no critério de reversão do corpo do PR.
- **A1 do PR 1820** (chave própria para desligar a promoção) segue aberto, fora deste PR, como o corpo declara.
- **Antes da main e do K3.** A promoção num projeto real, fora do sandbox, segue sem medida e fica comigo. Hoje o custo nas máquinas é quase nulo, porque a espera automática segue desligada.

## Medida
Árvore sintética de 30.005 arquivos e cerca de 490 MB, numa máquina de 4 núcleos com carga entre 18 e 26. Rodou a função `selar_esperas` da `forge-copia` da branch (a conferência inteira e, na última, a promoção), chamada direto numa pasta descartável, com a pasta de estado própria.

| Caso | Parede | CPU | Pico de memória |
|---|---|---|---|
| Cache quente, sem promover | 2,7 s | 1,1 s | 51 MB |
| Dados fora do cache, sem promover, 3 vezes | 18,5 a 30,1 s | 1,7 a 2,0 s | 50 MB |
| Dados fora do cache, promoção real com teto de 60 s | 30,7 s, `rc=0` | 1,9 s | 50 MB |

O tempo a frio é quase todo leitura de disco. Os dados saíram do cache por `posix_fadvise`; os metadados continuaram nele. Não medidos: máquina recém-ligada e uma pasta de dependências real.

## Execução
- `tests.test_jarvis_promove_dependencias` no sha revisado: 16 testes, OK. Checagem de sintaxe e `shellcheck` em `scripts/jarvis` sem apontamento.
- CI do sha revisado: suíte (10 partes), instalação, catraca e as duas specs de mutação verdes. Mutantes não rodados à mão.
- O diff não toca `.github/`, `Dockerfile`, `compose` nem IaC.

## Custo e rollback
- Sem runner, cache, artefato ou serviço novo (`R-CUSTO`).
- **Desligar:** `FORGE_LIMPEZA=0` na abertura; a sessão tmux aberta precisa ser fechada e aberta de novo.
- **Voltar atrás:** reverter o commit na `develop` e publicar a versão; o atalho pega o plugin na abertura seguinte. Sem migração.
