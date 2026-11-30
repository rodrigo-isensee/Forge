---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v0481-teste-idioma
commit: 1d8ab18625f91b5d44c6b913686cc4d20ff6c2d6
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: teste da trava do pre-push com idioma fixo (E14.814, PR 1069)

- ci: 1d8ab18625f91b5d44c6b913686cc4d20ff6c2d6 verde (`gh pr checks 1069`: suíte 1/5 a 5/5, catraca, instalação, teto de pulados, verificações longas, passos e pareceres pass; head do PR = Revisar-sha)

## Escopo
Diff contra a base: `tests/test_pre_push_trava.py` (+3 linhas: `AMBIENTE.update(LANG="C.UTF-8", LC_ALL="C.UTF-8")`) e fragmento de changelog. Nenhum código de produção, nenhuma regra nova: é correção de ambiente de teste, sem `CA-n` novo.

## Achados
- A1 (recomendado) tests/test_pre_push_trava.py:28 · o vermelho (R-QA) não se reproduz aqui: o módulo da base também passa com LANG/LC_ALL=en_US.UTF-8 (55 testes, ok, 4 pulados); a prova da correção é só o comentário do autor.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Teste da trava independe do LANG da máquina (E40.1) | `tests/test_pre_push_trava.py` inteiro, com LANG=en_US.UTF-8 (locale ausente) | idioma ausente na máquina | passa: 55 testes, ok, 4 pulados (1 por chown no sandbox) |
| Sem regressão no head | mesmo módulo na base e no head | n/a | base e head iguais (ok) |

## Provas
- Local (sem `-I`, que quebra o import por cwd): `cd tests && python3 -m unittest test_pre_push_trava` no head: `Ran 55 tests ... OK (skipped=4)`; também com `LANG=LC_ALL=en_US.UTF-8` e `pt_BR.UTF-8`.
- Base do módulo (`git show f5c014d93:tests/...`), mesmas variáveis: `OK (skipped=4)`; o vermelho não aparece, ver A1.
- `LC_ALL=en_US.UTF-8 bash -c true` imprime o aviso setlocale nesta máquina, mas o módulo da base já o absorve (`apoio_locale`), então o pino é defensivo.
- Mutação: não se aplica (sem código de controle no diff).
