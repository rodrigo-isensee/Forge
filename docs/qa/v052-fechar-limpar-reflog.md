---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-reflog
commit: 748e71af3288097dd03708df617a0ff8c3172b48
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-29
---
# QA: v052, limpeza de clones do fechamento, terceira passada (E900.745, PR 1941)

Visto só o que mudou desde `e33228a28bd7e59cebba1a3b90a31984cc8d5884`, fora o que veio da develop: o commit `73d9936e98d1d15e02d137ed8cc26ee4700d7d62`. Pelo script inteiro, os quatro casos do conserto ficam, com o motivo na tela e o arquivo nomeado; na árvore anterior os mesmos quatro saíam. A cópia sem nada único segue saindo, em repositório sha1 e sha256.

afrouxamento real: nenhum. A conferência do reflog só ficou mais estreita: o sha passa a ter o tamanho único do formato do repositório (antes valiam os dois), e o byte nulo, o `tr` ou o `cmp` que falhem seguram a cópia. Se o git não diz o formato, vale 40 e o reflog sha256 não casa: fica (lido no código, não sondado). Não achei caso que ficava antes e agora sai.

CI: `gh pr checks 1941` no `commit:` com tudo verde fora `bateria (espera parecer)`, inclusive as cinco specs de mutantes e as dez partes da suíte; `catraca` verde.

- ci: 748e71af3288097dd03708df617a0ff8c3172b48 verde

## Achados
- A1 (recomendado) bin/forge-fechar:1139 · Segue aberto da segunda passada, fora do diff: aviso do git no rev-list prende cópia sem nada único (`.git/info/grafts` vazio), com o motivo falando em reflog. Bug baixo, nada se perde. Código igual; não reexecutado.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 reflog lido só em parte pelo git segura a cópia | CT-01 | sha do tamanho de outro formato, byte nulo no autor, zeros de autor a autor e de mensagem a mensagem | passou |
| CA-2 cópia sem nada único segue saindo | CT-02 | sha1 e sha256; gc, expirado, destacado, stash descartado, pack-refs, branch renomeada | passou, com a exceção do A1 |
| CA-3 o motivo sai na tela e nomeia o arquivo | CT-03 | reflog de HEAD e de ref remota | passou |

## Cenários e resultado real
Sondas do QA pelo `--limpar`, em clones, origem e pasta de cópias descartáveis, com o ambiente temporário da própria suíte; nenhuma cópia real foi tocada. As mesmas sondas rodaram na árvore de `e33228a28`.

| Cenário | `commit:` | `e33228a28` |
|---|---|---|
| sha1: sha do tamanho de outro formato; byte nulo no autor; zeros no autor; zeros na mensagem | ficaram, com o arquivo | saíram |
| sha1: reflog todo zerado; zeros no fim; zeros em reflog de ref remota | ficaram, com o arquivo | ficaram |
| sha256: linha com sha cortado em 40; byte nulo no autor | ficaram, com o arquivo | saíram |
| sha256: commit só no reflog, linha íntegra | ficou, com o motivo | ficou |
| sem nada único, sha1 e sha256 (sete formas cada) | saíram | saíram |

Módulo do diff, no `commit:`: `python3 -m unittest tests.test_fechar_limpar_clone` deu `Ran 79 tests`, `OK`, sem pulados.

Vermelho antes do verde (saída de `bin/forge-testes --vermelho e33228a28bd7e59cebba1a3b90a31984cc8d5884 --modulos test_fechar_limpar_clone`, só o cabeçalho, as linhas que provam e a contagem):

```
vermelho: base=e33228a28bd7 head=748e71af3288 módulos=test_fechar_limpar_clone (restrito por --modulos)
tests.test_fechar_limpar_clone.LimparCloneNaoListado.test_reflog_com_bloco_de_zeros_fica · H=ok · B=falha · prova (asserção)
tests.test_fechar_limpar_clone.LimparCloneNaoListado.test_reflog_com_linha_estragada_fica · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=77; prova (asserção)=2
```

O teste da cópia sha256 sem nada único passa na base: guarda comportamento que já valia.

Mutantes: `bin/forge-mutante --cobertura --base e33228a28bd7e59cebba1a3b90a31984cc8d5884` dá as linhas de guarda mudadas em `bin/forge-fechar` (1112, 1113 e 1118) como cobertas pela quinta spec; o que sai sem mutante é a versão dos manifestos, vinda da develop. A rodada é a do CI (cinco jobs `mutação (specs do diff)` verdes); não rodei localmente, por ordem do brief.

## Limites do que foi visto
- A suíte completa é a do CI; o log dos jobs de mutação não foi lido.
- O que veio da develop no merge não foi revisto.
- As sondas rodaram como root: arquivo sem permissão de leitura não foi exercitado.
