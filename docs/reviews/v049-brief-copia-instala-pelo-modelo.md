---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-instala-pelo-modelo
commit: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, brief manda criar a cópia com --instalar (PR 1822, E1.3988, corte K5)

Revisão da etapa E1.4005, por instância que não escreveu o código, no diff de 001483881105502a589496723c1070a5a1880660 a 28dc05e2bc7698e1bacdb4b7b84b6abe11198295.

## Achados
- A1 (recomendado) bin/forge-check:12433 · A frase proíbe instalar à mão, mas não diz o que fazer quando o `--instalar` sai 1 (sem rede, por exemplo): a cópia fica criada sem as dependências (bin/forge-copia:709) e o agente fica sem saída escrita. Sugestão: "se falhar, relate".
- A2 (recomendado) bin/forge-check:12552 · Enquanto a espera automática seguir desligada (bin/forge-copia:682, corte K3), projeto com lockfile e sem modelo instala tudo em cada cópia, também na de parecer, que antes não era mandada instalar. Sugestão: juntar depois do K3 ou na mesma versão.
- A3 (recomendado) skills/checagem-do-brief/por-tema.md:5 · A receita da cópia nova ainda mostra o `forge-copia clone` sem `--instalar`, diferente do brief gerado. Sugestão: citar a opção em outro PR, junto do K3; não segura este.

## Sondas

## Parecer
Aprovado. O diff faz o que o corte K5 pede, com 9 linhas mudadas no código, dentro do teto por item.

- **Linha da cópia de código** (bin/forge-check:12555): traz `--instalar` no fim do comando e a frase. A troca de clone por worktree, que a linha manda no Forge, também aceita a opção (bin/forge-copia:2121).
- **Linha da cópia de parecer** (bin/forge-check:12551): traz `--revisao --instalar`. No forge-copia, a instalação roda só depois da branch criada no head remoto (bin/forge-copia:2146); a opção não muda o ponto de partida do revisor.
- **Projeto sem dependências:** sem lockfile, o `--instalar` só avisa e devolve 0 (bin/forge-copia:712). O teste novo prova isso com os caminhos versionados do próprio Forge.
- **Cópia já criada** (bin/forge-check:12548) e **worktree no repositório do código** (`linha_da_copia_local`): sem mudança, como o PR declara.
- **Teste que cai sem o código:** com o `bin/forge-check` da base e o teste novo, `BriefMandaInstalar` reprova nos 2 testes (4 falhas: código, review, segurança e QA). No head, os 3 testes do arquivo passam.
- **Asserções mudadas em `tests/test_forge_copia.py`:** acompanham o texto novo, sem afrouxar. `BriefSugereACopia` e `BriefCitaACopiaJaCriada`: 27 testes, OK.
- **Mutantes declarados** (`tests/mutantes/v049-brief-copia-instala-pelo-modelo.json`): cobrem a opção e a frase em cada linha. O job de mutação das specs do diff passou no CI do head. A rodada local não executou: o semáforo da máquina recusou por CPU.
- **Citação na skill de checagem do brief:** outro PR (A3). O texto atual não proíbe a opção, e `skills/trabalho-em-paralelo/ritmo-e-corte.md:53` já manda usá-la.

Não verificado: instalação real de dependências dentro do sandbox, com e sem rede.

- ci: 28dc05e2bc7698e1bacdb4b7b84b6abe11198295 verde
