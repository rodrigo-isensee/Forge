---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-nome-com-espaco
commit: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-01
---
# QA: v052, pronto rápido com nome de arquivo com espaço (PR 2072, E900.1592)

Aprovado. Nas stacks `python` e `node-react`, em `sh`, `dash` e `bash`, cada nome de arquivo chega à ferramenta como um argumento só, o nome comum segue igual e ferramenta que falha continua reprovando. As ferramentas foram falsas; as reais não rodaram (ver "Não verificado").

Afrouxamento real: não. Nas sondas, nada que o comando da base barrava por defeito da ferramenta ou do nome citado pelo git passou a ser aceito. O que muda de reprovado para aprovado é o envio barrado só porque o nome se partia.

- ci: a9f7b4d72bb8a72aa213df6f2551d151cddd82ef verde

Lido em `gh pr checks 2072`, com o head do PR no mesmo sha: 25 aprovados, 5 pulados e 2 pendentes, que são `bateria (espera parecer)` e `pareceres` (faltam os pareceres). Os dois jobs de mutação das specs do diff passaram; os mutantes não foram rerrodados à mão.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1 nome com espaço, traço, colchete ou acento chega inteiro | `test_cada_nome_chega_como_um_argumento_so`; S1 | caractere especial | passou |
| CA-2 nome comum segue igual | S2 (base contra head) | n/a | passou |
| CA-3 lista vazia e só apagado conferem o que conferiam | `test_lista_vazia_nao_confere_tudo_...`; S2 | vazio, sem merge-base | passou |
| CA-4 ferramenta que falha reprova | S3, S5 | falha da ferramenta | passou |
| CA-5 pre-push.local de projeto novo de ponta a ponta | S5 | n/a | passou |
| CA-6 troca à mão em projeto já criado | S6, S7 | comando anterior | passou |

## Sondas
- S1 · 23 nomes: traço, espaço nas pontas ou duplo, colchete, glob, `$`, `;`, `&`, acento, pasta com espaço · espera: um argumento cada, igual ao nome · obtido: igual, nas 2 stacks e 3 shells
- S2 · comum, só texto, sem mudança, só apagado e sem merge-base, base contra head · espera: mesmas chamadas e código · obtido: iguais, nas 2 stacks e 3 shells
- S3 · cada uma das 3 ferramentas de cada stack sai 7, com nome com espaço · espera: comando reprova · obtido: 7 em todas
- S4 · nome com aspa, barra invertida, tabulação ou quebra de linha · espera: barrado como na base · obtido: barrado na base e no head
- S5 · forge-init do head, hooks ligados, envio a remoto local, com ferramenta falhando e depois todas certas · espera: recusa e depois aceita · obtido: recusa sem criar a ref; depois a ref chega
- S6 · forge-init da base e a troca do corpo do PR na linha `rapido` · espera: comando igual ao novo e envio com `a b` e `host[s]` passa · obtido: idêntico; antes reprovava, depois passa
- S7 · troca do começo nos comandos anteriores do histórico das stacks que começam por `set -e; git` · espera: rodam com nome com espaço · obtido: as formas testadas saem 0
- S8 · `IFS` já definido no ambiente de quem chama · espera: mesmas chamadas · obtido: iguais nos 3 shells

## Cenários e resultado real
- Os comandos mais antigos do histórico começam por outra coisa; para eles o corpo do PR manda copiar o comando inteiro, que é o da S6.
- `python3 -m unittest -q tests.test_stack_python tests.test_prepush_k152`: 33 testes, OK.
- Sondas S1 a S8: módulo temporário do QA em `tests/` da cópia de revisão, sobre as classes do projeto e em repositórios descartáveis; apagado antes deste commit. Na primeira rodada, o caso sem merge-base falhou por erro da sonda (a base do repositório tinha um nome com espaço, que o comando anterior partia); corrigido o preparo, o teste passou nas duas stacks.
- Os testes do diff que geram projeto aplicam o patch de `docs/propostas/k152-pre-push.md`, que o modelo ainda não tem; a S5 e a S6 rodaram com o modelo como está. Rodando como root, falha de permissão de arquivo não apareceria.

Vermelho antes do verde (`forge-testes --vermelho 987e016236f918825bbb89da9148a15437bd3a91 --modulos test_stack_python`):

```
vermelho: base=987e016236f9 head=a9f7b4d72bb8 módulos=test_stack_python (restrito por --modulos)
revertidos à base: changelog.d/v052-pronto-nome-com-espaco.md, stacks/node-react/pronto.md, stacks/python/pronto.md
mantidos no HEAD: tests/mutantes/v048-pronto-falha-fechado.json, tests/mutantes/v052-pronto-nome-com-espaco.json, tests/test_stack_python.py
tests.test_stack_python.NomeDeArquivoNoProntoRapido.test_cada_nome_chega_como_um_argumento_so · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=5; prova (asserção)=1
```

Os outros 5 testes do módulo passam na base: guardam o que não podia mudar.

## Não verificado
- `ruff`, `mypy`, `eslint` e `prettier` reais: não há instalação global nem no projeto; nada foi instalado. Fica sem prova como cada um lê um caminho com colchete, chaves ou parênteses.
- Shells além de `sh`, `dash` e `bash`.
