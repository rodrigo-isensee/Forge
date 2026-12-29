---
tipo: qa
contrato: 1
pedido: release-0.51.1
branch: melhoria/release-0.51.1
commit: be6c4a0480fb10ed7af41774134a60caabc7d30c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-29
---
# QA: release-0.51.1 (a leva contra a main)

Julga o conjunto de `origin/main..be6c4a0480fb10ed7af41774134a60caabc7d30c` (PR 1933, 34 PRs). Cada PR já tem parecer próprio; aqui não se rejulga um a um.

**Veredito: aprovado.** Nada encontrado que quebre quem atualiza da 0.51.0 ou que perca dado. Um achado recomendado, que só aparece em quem volta à 0.51.0.

- ci: be6c4a0480fb10ed7af41774134a60caabc7d30c verde

CI lido por `gh pr checks 1933` (run 52481836758): as dez partes da suíte, instalação, mutação, teto de pulados e catraca verdes; pendente só `bateria`, que espera o parecer. Suíte e mutação não rodaram localmente (ordem do brief: máquina carregada).

afrouxamento real: não. A marca só mexe em versão e CHANGELOG; os 34 PRs não mudam `docs/regras`, `tests/config.json`, `.github` nem `.githooks`, e os pareceres de cada um dizem o mesmo. O que a catraca acusa contra a main são arquivos protegidos e uma exceção declarada, na tabela.

| Regra | O que a catraca acusa (`--modo regras --base origin/main`, catraca deste head) | PR | Afrouxa? |
|---|---|---|---|
| `R-QA` | duas condições apagadas de `hooks/conformidade.py`, sem mutante | #1904 | não; exceção declarada |
| `R-CONFORMIDADE` | `bin/forge-check` | #1910 | não |
| `R-CONFORMIDADE` | `bin/forge_pareceres.py` | #1902 | não |
| `R-CONFORMIDADE` | `bin/forge-mutante` | #1911 | não |
| `R-CONFORMIDADE` | `hooks/_autoria.py` | #1915 | não |
| `R-CONFORMIDADE` | `hooks/_comum.py` | #1922 | não; recusa mais |
| `R-CONFORMIDADE` | `hooks/conformidade.py` | #1904 | não; recusa mais |
| `R-CONFORMIDADE` | `tests/catraca.py` | #1897, #1915, #1935 | não; recusa mais |

A catraca da base (0.51.0), que o CI usa, não protege `bin/forge-mutante` nem `hooks/_autoria.py`: o corpo diz isso e a contagem confere.

**Exceção `R-QA` do #1904.** O corpo a declara certo: a regra, as duas comparações que saíram (a catraca confirma em `hooks/conformidade.py`, as duas apagadas), a autorização limitada ao título daquele PR e a palavra ainda pendente para a promoção e a main. Este parecer não a trata como aceita nem como falta.

## Achados

- A1 (recomendado) hooks/salvar.py:35 · Ao voltar à 0.51.0, a cópia criada pela 0.51.1 com os hooks ligados fica fora do salvamento automático (config_permitida=False no salvar da 0.51.0), sem aviso no corpo nem no CHANGELOG. Saída: git -C <cópia> config --unset core.hooksPath.

## Severidade do achado
Severidade média: rede de segurança secundária, contorno simples, nada se apaga e a limpeza das duas versões aceita a cópia. Vira cartão (`R-QA`).

## Critério → teste → resultado
| Critério (E2.2) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 projeto novo | CT-01 | projeto vazio, sem `package.json` | passou |
| CA-2 atualização da 0.51.0 | CT-02 | projeto criado na versão anterior | passou, pelas funções |
| CA-3 volta à 0.51.0 | CT-03 | atualização já mesclada | passou, pelas funções; ver A1 |
| CA-4 cópia e limpeza juntas | CT-04 | cópia com hooks ligados; duas versões | passou, com os limites abaixo |
| CA-5 como os 34 PRs se juntam | CT-05 | conflito de merge; lista do corpo | passou |
| CA-6 falta algo para quem atualiza | CT-06 | `n/a` | nada que quebre; A1 para quem volta |
| CA-7 afrouxamento e exceção | CT-07 | `n/a` | passou |

## Cenários e resultado real
Ensaio em pasta descartável, com `HOME`, configuração do Claude e origins próprios servidos em loopback; nada na instalação da máquina.

- **CT-01.** `forge-init` da 0.51.1 criou 39 arquivos e `.forge/versao` 0.51.1; commit e envio passaram pelo pre-push; `doutor.py` saiu 0 sem `erros.log`; `forge-check docs` ok.
- **CT-02.** Claude Code instalou a 0.51.0 pela tag, e o projeto nasceu nela. Com a entrada `extraKnownMarketplaces.forge` descartável apontada para `v0.51.1`, `trocar_marketplace` subiu o plugin (0.51.0 → 0.51.1). `forge-upgrade --simular` não gravou; o real criou `forge/upgrade-0.51.1` com um commit, `.forge/versao` 0.51.1, `docs` ok. Sem migração nova.
  - Sem apontar a entrada antes, o Claude Code 2.1.358 recusa a troca. Não é desta leva: `bin/forge-atualizar` e `bin/forge_versoes.py` não mudam, e o atualizador já trata a recusa.
- **CT-03.** Mesma troca para baixo (0.51.1 → 0.51.0) e `voltar_projeto`: branch `forge/voltar-0.51.1` com `.forge/versao` 0.51.0; `doutor.py` e `forge-check docs` da 0.51.0 ok nos dois projetos.
- **CT-04.** `forge-copia clone` da 0.51.1 ligou `core.hooksPath=.githooks`; commit e envio rodaram o pre-push. Salvar da 0.51.1 aceita a cópia; o da 0.51.0 recusa (A1). `config_da_copia` das duas versões aceita. `varrer --seco` das duas a manteve por uso recente; `limpar` a manteve porque não há `gh` para o origin local. Nada foi apagado.
- **CT-05.** 34 PRs na história contra os 34 do corpo; `git log --remerge-diff --merges` sem resolução manual; da develop `3d2de631` ao head, só versão, CHANGELOG e os 34 fragmentos (35 entradas). CI do push `3d2de631` (run 52479938741) verde.
- **CT-06.** O corpo traz "Para quem atualiza"; a 0.51.0, lendo o código, não promove como modelo a sobra `apagando-`, porque o nome não casa com o da espera.
- **CT-07.** Catraca rodada no head; tabela acima. Os pareceres somados pela leva são 102, todos `aprovado`.

Acessibilidade: não se aplica (sem interface).

## O que não foi verificado
- Os comandos `forge atualizar` e `forge voltar-versao` de ponta a ponta: recusam rodar de dentro do Claude Code, e a recusa não foi contornada. Ensaiadas as funções e scripts que eles chamam.
- `varrer --apagar` e `--entregues`: só rodam fora do sandbox. A remoção de fato fica com os testes do CI.
- Instalação de dependências entre cópias irmãs (o ensaio não tem lockfile) e divisão de blocos em disco.
- Sessão real do Claude Code com os hooks carregados; placar de mutação e bench da versão.
