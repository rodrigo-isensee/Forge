---
tipo: revisao-devops
contrato: 1
pedido: v049
branch: melhoria/v049-atalho-promove-dependencias
commit: c9ce93d834234ee86efc3ed974ef8434c17f6a67
parecer: aprovado
revisor: forge:devops-engineer
data: 2026-12-26
---
# Review de devops: v049-atalho-promove-dependencias (E1.3992, PR 1820, corte K4)

- ci: c9ce93d834234ee86efc3ed974ef8434c17f6a67 verde

## Achados
- A1 (recomendado) scripts/jarvis:218 · a promoção não tem chave própria: só `FORGE_LIMPEZA=0` a desliga, junto com toda a limpeza das cópias, e o disco volta a crescer. Uma variável só dela, repassada na linha do tmux, permite desligar a promoção sem isso.
- A2 (recomendado) scripts/jarvis:225 · `promover-<projeto>.log` é reescrito a cada passada, sem data nem duração: um corte (`rc=124`) some na passada seguinte, e o critério de reversão (fechar além do teto pela promoção) não se confere depois. Gravar data e segundos.

## Parecer
Aprovado: pode rodar nas máquinas dos projetos. Nenhum defeito provado que bloqueie. Hoje o custo é quase nulo, porque a espera automática segue desligada e sem espera nada roda além de um `ls`.

| Pergunta | Resultado | Evidência |
|---|---|---|
| Processador por passada | sem espera, nenhum `python3`; com espera, cerca de 1 s de CPU por 490 MB | `scripts/jarvis:221-223`; medida abaixo |
| Disco por passada | a promoção é um `rename`, sem copiar as dependências; grava a âncora e o registro | `promover` em `bin/forge-copia` |
| Trava comum aos projetos | presa só enquanto confere (cerca de 1 s por 490 MB, com cache quente); teto de 300 s | o achado de 60 s é o A1 do parecer de segurança; concordo e não repito |
| Processo que sobra | fechar, `SIGTERM` e `SIGHUP` passam pelo trap, que mata o grupo do laço; com `SIGKILL`, a promoção em curso vai no máximo até o teto e o laço sai depois do `sleep` | `scripts/jarvis:232-243`; `test_fechar_mata_a_promocao_em_curso`; sonda dos sinais do review |
| Crescimento do log | não cresce entre passadas: uma rodada, uma linha por espera | `scripts/jarvis:225` |
| Código da sessão e teto do fechar | a promoção fica por último, só com o que sobra, e não muda o código | `scripts/jarvis:186-188` |

## Medida
Árvore sintética de 30.000 arquivos e 490 MB, função `manifesto` da `forge-copia` do head, máquina de 4 núcleos com carga 20: 1,1 s e 1,0 s de parede, 1,0 s e 0,9 s de CPU, até 50 MB de memória. Os arquivos acabavam de ser escritos (cache quente); a leitura fria do disco não foi medida, e uma pasta de dependências real também não.

## Desligar e voltar atrás
- **Desligar:** `FORGE_LIMPEZA=0` na abertura. Sessão tmux aberta só é reanexada, então é preciso fechá-la e abrir de novo.
- **Voltar atrás:** reverter o commit na `develop` e publicar a versão; o atalho pega o plugin na abertura seguinte, e a sessão já aberta mantém o código antigo até fechar. Sem migração.
- **O que fica:** os modelos em `<projeto>/.forge/deps/<chave>` e as âncoras na pasta de estado. Para desfazer um, apagar os dois.

## Antes da main e do K3
- A promoção num projeto real, fora do sandbox, segue sem medida. Ela depende do K3 para nascer sozinha, e o desenho a deixa comigo antes da `main`.
- Disco: cada lockfile novo cria um modelo (cerca de 490 MB no projeto de origem) que nada apaga ainda. É a P4.4 do desenho, a fazer antes de 30 dias da primeira promoção. Sem o K4 as esperas é que se acumulariam.
- A sobra `.manifesto.novo` de uma promoção cortada (A1 do review) também repete a conferência a cada passada até a espera vencer, em 7 dias.

## Execução
- `tests.test_jarvis_promove_dependencias` no head: 14 testes, OK. `bash -n` e `shellcheck` em `scripts/jarvis` sem apontamento.
- CI do sha revisado: suíte (10 partes), instalação, catraca e as duas specs de mutação verdes.
- O diff não toca `.github/`, `Dockerfile`, `compose` nem IaC; sem custo de dinheiro, runner, cache ou artefato novo (`R-CUSTO`).
