---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-24
---
# QA: v049, forge-fechar confere a cópia (PR 1721)

- ci: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b verde

Afrouxamento real: não. O diff só acrescenta recusas e restrições ao git do script; nenhum portão, check ou parecer muda, e os ganchos do projeto e a config do usuário seguem valendo (testados). Nos três testes antigos ajustados, mudou o ambiente de brinquedo, não o que eles conferem.

## Achados
- A1 (recomendado) bin/forge-fechar:640 · o --dry-run não confere a pasta de ganchos nem o destino do envio: a cópia passa no ensaio sem aviso e a rodada real recusa. Declarado no cabeçalho; vale o ensaio avisar.
- A2 (recomendado) bin/forge-fechar:184 · a recusa não mostra o valor achado. Com o valor na config da worktree, o comando sugerido não resolve (reproduzido); sem valor e com gancho em .git/hooks, a consulta sai vazia e o comando desliga esse gancho sem avisar.
- A3 (recomendado) bin/forge-fechar:203 · a correção manda `git config --unset-all <chave>`, que só mexe na config local: chave vinda da config da worktree ou de arquivo incluído não sai com ele (lido do comportamento do git, não reproduzido).

## Critério → teste → resultado
Sem especificação de tela: os critérios são os do brief e das etapas. CT-1 a CT-6 são sondas em repositório descartável, com o origin servido de pasta local, sem rede e sem envio ao GitHub.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 cópia comum segue | CT-1 | com `.githooks`; sem pasta nem gancho; pasta global do usuário | passou: os três chegam ao passo 1 |
| CA-2 worktree segue ou recusa | CT-2 | `.githooks`; outra pasta; config própria da worktree | passou: segue com `.githooks`, recusa nas outras duas |
| CA-3 pasta de ganchos configurada | CT-3 e `EnvioConferido` | outra pasta; caminho absoluto; `.githooks/` com barra; gancho em `.git/hooks` | passou: recusa. Caminho absoluto para o próprio `.githooks` também é recusado; o comando sugerido resolve |
| CA-4 mensagem permite corrigir | CT-4 | seguir a mensagem ao pé da letra | passou nos casos comuns; ressalvas em A2 e A3 |
| CA-5 `--dry-run` | CT-5 | ganchos, destino, rede, `--limpar` | parcial, como o texto declara: recusa o que afeta a busca; não recusa ganchos nem destino do envio (A1) |
| CA-6 destino e rede | CT-6 e `EnvioConferido` | pushurl; ajuste de rede inofensivo na cópia | passou: recusa antes de começar |

## Respostas às perguntas do brief
- **Segue ou recusa como o texto diz?** Sim, nas cópias comum, worktree e com pasta configurada. Também rodei só as duas conferências na cópia principal e no meu clone de revisão: envio e busca passam (rc=0).
- **A mensagem ajuda quem não programa?** Em parte. Diz que nada foi feito e dá o comando nos casos comuns, mas usa termos do git, não mostra o valor achado e não cobre todos os casos (A2, A3).
- **A recusa cobre o `--dry-run`?** Só o lado da busca. Pasta de ganchos e destino do envio não são conferidos no ensaio, inclusive em `--limpar --dry-run`, que sai 0 onde o `--limpar` recusa.

## Cenários e resultado real
- CI do head: `gh pr checks 1721` antes de qualquer envio de parecer, todo verde fora `bateria (espera parecer)` (10 partes da suíte e 7 specs de mutação).
- `tests.test_fechar_sem_auto` e `tests.test_fechar_check_da_arvore`: 26 testes, OK. Recorte `promover` de `tests.test_fechar.Fechar`: 6 testes, OK.
- `tests.test_fechar_git_neutro`: verde no HEAD pela rodada de vermelho abaixo.
- `bin/forge-mutante --cobertura --base 66bf0d2740f241466198596926313ef2b2534621`: rc=0, 49 linhas cobertas; as 3 "texto sem mutante" (linhas 217, 271 e 273) declaram variável ou repassam a chamada, não são guarda. A mutação rodou só no CI, como manda o brief.

```
vermelho: [1/1] test_fechar_git_neutro H 86.8 s, B 68.9 s; 163 s no total
vermelho: base=66bf0d2740f2 head=8c0eb0ad9fdb módulos=test_fechar_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-fechar, bin/forge-testes, changelog.d/v049-fechar-git-neutro.md
contagem: não prova (passa na base)=14; prova (asserção)=29
```
rc=0. Os 14 que passam na base guardam o que já valia e deve continuar valendo (ganchos e rede do usuário, contador herdado, ganchos no envio).

## Acessibilidade
Não se aplica: ferramenta de linha de comando; a saída é texto puro.
