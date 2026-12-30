---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-nomes-e-saida
commit: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, PR 2002, nomes e saída da ferramenta de mutação (E900.1083)

Aprovado. Os três defeitos descritos no PR se reproduzem na base `15d93b6c4` e estão corrigidos no head. O nome com acento e espaço segue aceito e sai inteiro. Sem achado.

afrouxamento real: não. Toda recusa da base continua, com o mesmo código de saída. Há uma recusa nova (spec de nome fora do UTF-8 na árvore de trabalho, que saía com 0 e sai com 2). A troca do caractere de controle ou de formatação por `?` só muda o texto impresso: o código da `--cobertura` é decidido sobre as linhas sem a troca. Os dois mutantes antigos reapontados guardam a mesma guarda com o mesmo teste, e nenhum teste saiu nem perdeu asserção.

- ci: 00c93ef0c8a2cdeeeed2d1c024b037b21299c66b verde

## Plano (obrigações do brief)
O-1 quebra de linha no nome da spec; O-2 quebra de linha no nome do arquivo conferido; O-3 spec de nome fora do UTF-8 ou com inteiro enorme; O-4 nome comum, com acento e espaço; O-5 nenhum controle mais fraco. Permissão e acessibilidade: não se aplicam (ferramenta de linha de comando, sem papel de usuário nem tela).

## Critério → teste → resultado
Os testes são os de `tests/test_mutante_nomes_e_saida.py`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O-1 | `..._no_nome_da_spec_nao_forja_linha_da_conferencia` e `..._da_recusa` | desencontro e JSON quebrado; `--base` e `--todas` | passou |
| O-2 | `..._no_nome_do_python_nao_forja_linha_da_cobertura` | `.py` com quebra de linha | passou |
| O-3 | `..._fora_do_utf8_e_recusada_com_o_nome`, `..._ainda_nao_versionada_e_recusada`, `..._apagada_da_arvore_nao_conta` | versionada, nova e apagada; árvore e commit | passou |
| O-3 | `test_inteiro_enorme_e_recusado_com_o_nome_da_spec` | acima do limite de dígitos do Python | passou |
| O-4 | `test_nome_com_acento_e_espaco_segue_aceito_e_inteiro_na_saida` | acento e espaço | passou |
| O-5 | sondas base x head abaixo, `--conferir` e `--cobertura` do diff | código de saída por caso | passou |

## Base e head lado a lado
Cópias extraídas por `git archive` da base e do head; um repositório descartável por caso, com `python3 -I`.

| Caso | base | head |
|---|---|---|
| Quebra de linha no nome da spec, desencontro (`--base`, `--todas`) | rc 1, o nome abre linha própria | rc 1, uma linha por desencontro, com `?` |
| A mesma spec com JSON quebrado, `--conferir` | rc 2, duas linhas | rc 2, uma linha |
| A mesma spec com JSON quebrado, `--cobertura` | rc 2, sem o nome | rc 2, uma linha com o nome |
| `.py` com quebra de linha no nome, `--cobertura` | rc 1, linha a mais na saída | rc 1, uma linha |
| `.py` com CR, ESC e U+2028 no nome | rc 1, caracteres crus | rc 1, `?` no lugar |
| Spec fora do UTF-8 com trecho inexistente, árvore, versionada ou nova | rc 0 no `--base` | rc 2, com o nome |
| A mesma, junto de uma spec boa | rc 0 no `--base`; rc 1 no `--todas` | rc 2 nos dois |
| A mesma, única spec, `--todas` | rc 2, diz que não há spec | rc 2, com o nome |
| A mesma no commit (`--rev HEAD`, `--cobertura`) | rc 2 | rc 2, mensagem igual |
| A mesma apagada da árvore | rc 0 | rc 0 |
| `.py` de nome fora do UTF-8 | cobertura rc 2, conferência rc 0 | igual |
| Inteiro de 5000 dígitos (`--base`, `--todas`, `--cobertura`) | rc 2, sem o nome | rc 2, com o nome |
| Nome com acento e espaço, certo e com desencontro, três modos | rc e saída | iguais, nome inteiro |
| Nome com espaço sem quebra, emoji e acento decomposto | nome inteiro | igual |
| Nome com junção de largura zero (formatação) | rc 1, nome cru | rc 1, `?` no lugar |
| Trecho do `--trecho` que não aplica | rc 2, duas linhas | rc 2, uma linha |

## Testes e provas
- `python3 -m unittest -q tests.test_mutante_nomes_e_saida`: `Ran 8 tests in 4.213s`, `OK`.
- `bin/forge-testes --vermelho 15d93b6c49de42a3d3e88e649d4c1ef7a6a15f0f --modulos test_mutante_nomes_e_saida`, saída 0:

```
vermelho: base=15d93b6c49de head=00c93ef0c8a2 módulos=test_mutante_nomes_e_saida (restrito por --modulos)
revertidos à base: bin/forge-mutante, changelog.d/v052-mutante-nomes-e-saida.md
contagem: não prova (passa na base)=2; prova (asserção)=6
```

Os dois que passam na base guardam o que já valia: o nome comum e a spec apagada.

- `bin/forge-mutante --cobertura --base 15d93b6c4...`: só as duas linhas `spec editada` (`guarda-sem-mutante-6.json` e `-7.json`); nenhuma condição sem mutante.
- `bin/forge-mutante --conferir --base 15d93b6c4...`: `conferidas: o trecho de cada spec do diff está no lugar`.
- Mutação: não rodou nesta máquina (carga, conforme o brief); valem os checks `mutação (specs do diff)` do head, verdes nas três specs do diff, inclusive `tests/mutantes/v052-mutante-nomes-e-saida.json`.
- A junção do texto de erro do `git apply` numa linha, em `aplicar_trecho`, não tem teste nem mutante; é forma de mensagem, não guarda (a troca por `?` na recusa da conferência já garante uma linha só).
- Merge sobre a `develop` atual, simulado por `git merge-tree`: sem conflito.
- Suíte: não rodada aqui; vale o CI do head.
