---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-pronto-aviso-curinga
commit: 11b283f808e788365edde4fe4b117de1309b0466
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-01
---
# Review: v052, aviso do curinga no pronto rápido das duas stacks (E900.1615, PR 2077)

## Achados
- A1 (recomendado) stacks/python/pronto.md:11 · "em outra linha" não diz qual: posto no fim do `pre-push.local`, o comando não roda enquanto a raiz não tem arquivo da stack (o `exit 0` sai antes, com sucesso). Dizer "antes da linha `read -ra`" ou avisar do `exit 0`, nas duas stacks.
- A2 (recomendado) templates/projeto/.githooks/pre-push.local:4 · o arquivo que o projeto recebe manda ajustar `rapido` (linhas 4 e 19) e não traz o aviso, que fica só no `pronto.md` do Forge. Levar uma linha do aviso ao modelo; o arquivo é travado, depende do dono.

## Sondas

## Parecer
**Aprovado.** O aviso é verdadeiro, claro e igual nas duas stacks. Os dois achados são recomendados e não pedem commit neste PR.

afrouxamento real: não. Mudam só dois textos e o fragmento do changelog; a linha `Pronto rápido:` das duas stacks tem o mesmo sha256 na base e no head. A frase retirada ("a ferramenta barra") era uma promessa do texto, não um controle.

- ci: 11b283f808e788365edde4fe4b117de1309b0466 verde

Run 53088934621: as 10 partes da suíte, a instalação e a mutação verdes; pendente só o status que espera o parecer.

### O texto é verdadeiro?
- **Curinga:** sim. Um laço sobre `scripts/*.sh` que pula arquivo inexistente passa por 6 arquivos sem o `set -ef` e por nenhum com ele, com código 0 nos dois casos. O laço que não pula roda `bash -n` no nome literal e acusa erro; por isso o "pode" do texto está certo.
- **Outra linha:** sim. No modelo preenchido, um laço posto depois da última linha achou os 2 arquivos da sonda, porque o `set -ef` vale só no `bash -c` do `rapido`. Sem arquivo da stack na raiz, ele não rodou (A1).
- **Nome entre aspas:** sim. Nenhum nome da lista de `tests/test_stack_python.py` tem aspa, barra invertida, tabulação ou quebra de linha. Numa sonda da stack python com aspa no nome e ferramenta falsa que recusa arquivo inexistente, o comando barrou (código 1).

### O texto é igual nas duas stacks?
Sim. O parágrafo novo e a frase trocada têm o mesmo sha256 nos dois arquivos.

### O que foi conferido
- `tests.test_stack_python` e `tests.test_comando_pronto` no head: 9 testes verdes.
- `R-NEUTRO`: termos neutros, sem nome de projeto.
- Commit único, mensagem no padrão e fragmento em `changelog.d/`, com a orientação para projeto já criado.
