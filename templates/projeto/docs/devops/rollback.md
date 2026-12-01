# Rollback

Propósito: explicar como desfazer uma entrega em linguagem simples, com o mesmo `scripts/pos-release` do pós-release. Público: o dono do projeto e o `devops-engineer`. Revisão: 2026-12-01.

O texto abaixo só explica. Quem manda é o script com o arquivo `docs/devops/rollback.passos`: o dono roda um comando só, sem roteiro de comandos digitado à mão.

## O que o rollback faz
Volta à versão anterior sem construir nada de novo: lê a tag anterior, reimplanta o **mesmo artefato** dessa tag (skill `ci-cd`, "Imutável e promovido"), confere a saúde, roda o smoke test e registra a versão e a hora. A migração de banco precisa ter volta escrita **antes** do deploy; sem ela, o rollback do código não basta.

## Como rodar
1. Ensaio, num alvo descartável: `ALVO_ROLLBACK=<alvo descartável> scripts/pos-release ensaio docs/devops/rollback.passos` (troque o nome da variável pelo que está em `alvo-variavel` no arquivo de passos).
2. Real, depois do ensaio verde: `ALVO_ROLLBACK=<alvo real> scripts/pos-release real docs/devops/rollback.passos`.

O alvo é sempre informado de forma explícita. Não existe valor de reserva. As garantias (alvo conferido antes do primeiro comando, parada no primeiro erro, linha de resumo `pos-release:`) são as do script, descritas em `pos-release.md`.

## O que fica em cada arquivo
- `docs/devops/rollback.passos`: os passos e as regras do alvo (versionado e revisado como qualquer mudança em entrega). Enquanto estiver sem passos, o script recusa rodar.
- Este arquivo: a explicação. Mudou um passo, atualize o `.passos`; a descrição de cada passo vai no nome dele.
