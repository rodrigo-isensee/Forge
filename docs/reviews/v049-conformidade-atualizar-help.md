---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-atualizar-help
commit: 2637561e06ea17f4f0a1692af5ac1c6b5489837d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (E1.2389, PR 1534, E1.2381)

## Achados
- A1 (recomendado) hooks/conformidade.py:4262 · o comentário diz que com envolvedor (env, nohup) a recusa segue, mas `env forge atualizar --help` e `nohup forge atualizar --help` passam (rc 0; o envolvedor sai antes). Inofensivo, só a ajuda; corrija o comentário ou fixe o caso num teste.

## Sondas

## Parecer
Aprovado. O diff faz o que a E1.2381 pede, nem mais nem menos: `forge atualizar` e `forge voltar-versao` com só `--help` ou `-h`, e os binários `forge-atualizar` e `forge-voltar-versao` com só a ajuda, deixam de ser recusados; qualquer outra forma segue com a recusa de R-CONFORMIDADE.

- Correção: conferi que a ajuda não age. `bin/forge` só faz `exec` do binário; `main` de `bin/forge-atualizar` e de `bin/forge-voltar-versao` imprime o uso e retorna 0 antes de qualquer ação quando há `-h` ou `--help`. A função exige igualdade exata da lista (`palavras[2:]` ou `palavras[1:]` igual a `["--help"]` ou `["-h"]`), então `--help --sim`, `--help=1`, `-h -h`, `forge -h atualizar` e `forge sugerir --help` seguem recusados.
- Sondas de contorno minhas (todas sem defeito): substituição `$(forge atualizar)` e crase depois da ajuda, `;`, `&`, `&&`, `||` e quebra de linha com a atualização em seguida: rc 2. `env forge atualizar` e `env forge atualizar --help --sim`: rc 2. Ajuda por `bash -c`, com redirecionamento ou variável de ambiente: rc 0, só a ajuda (ver A1 sobre o comentário).
- Custo: o passo novo roda só dentro do ramo que já ia recusar; o caminho comum não paga nada a mais.
- Tamanho: 13 linhas de código em `hooks/conformidade.py`, um comportamento (H1).
- Testes: amostra real da recusa como 1.º caso, 13 controles de recusa com piso afirmado, e testes da função para o subcomando e o programa errados. Commits: teste vermelho, correção, ajuste de custo; Conventional Commits em português. Fragmento em `changelog.d/`.
- Guardas: as 4 linhas de guarda mudadas (`hooks/conformidade.py:1221`, `:1222`, `:1223`, `:4262`) têm mutante declarado em `tests/mutantes/v049-conformidade-atualizar-help.json`; `forge-mutante --cobertura --base e2259c84` diz "coberta" nas 4, e o check `mutação (specs do diff)` passou no CI do head. A mutação local não rodou: a máquina estava acima do teto de carga (o `forge-mutante` saiu sem executar).
- Rodei à mão só os testes do item: `tests.test_conformidade_verde` nas classes `AjudaDaAtualizacao`, `SoAjudaPelaFuncao` e `AtualizacaoAtrasDoBusybox`, 7 testes OK.

- ci: 2637561e06ea17f4f0a1692af5ac1c6b5489837d verde
Checks do head concluídos e verdes, incluindo as 10 partes da suíte, a instalação e a mutação; fora ficam `catraca` e `bateria (espera parecer)`/`catraca (espera rótulo)`, que esperam o parecer ou o rótulo.
- suíte: rc=0 módulos=tests.test_conformidade_verde
