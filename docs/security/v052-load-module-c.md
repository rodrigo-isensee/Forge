---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-load-module-c
commit: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: 12 módulos de teste do forge-copia carregam a ferramenta pelo apoio (PR 1971, E900.859)

Sem achado. O diff só troca a forma de carga nos testes; `bin/`, `tests/apoio_carregar.py` e `tests/mutantes/` ficam iguais à base.

- ci: f1d054bbed4dced5379b2a9cc54f0eb8a16cd453 verde
- afrouxamento real: não; nenhuma asserção, teste ou guarda sai, cada uso carrega o mesmo arquivo com o mesmo nome e a carga que falha segue levantando erro

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
- **Pasta de testes no caminho dos programas isolados.** Os três programas que passam a recebê-la (`tests/test_forge_copia_base.py:1026` e `tests/test_forge_copia_deps.py:29`, usada em dois) seguem com `-I`; os outros três já a recebiam por `tests/proc_legivel.py`. Nenhum módulo de `tests/` tem nome da biblioteca padrão, de módulo de `bin/` ou de módulo de `hooks/`.
- **Quem é carregado de fato.** Num processo com `-I` e a pasta de testes na frente, só o apoio veio de `tests/`; a ferramenta e o módulo irmão vieram de `bin/`, e o estado dos agentes, de `hooks/`. A ferramenta põe a própria pasta na frente da de testes (`bin/forge-copia:191`).
- **Guardas com efeito.** Rodei o programa filho do manifesto com a carga antiga e a nova, nos dois modos: contra a ferramenta sã, os dois recusam a FIFO com a mesma saída; contra uma cópia descartável sem a recusa (`bin/forge-copia:478`), os dois leem, e a asserção do teste cairia. A troca não esconde a falha.
- **Trocas de função nos testes.** Nome repetido reexecuta no mesmo objeto, como antes (`tests/apoio_carregar.py`, com teste próprio), então as substituições feitas pelos testes seguem valendo no módulo que eles chamam.
- **Superfície.** Nomes e caminhos são constantes dos testes, sem entrada externa. Sem segredo, dependência, rede nem custo novo.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff inteiro, as duas conferências acima e os três módulos do brief (`test_apoio_carregar`, `test_forge_copia_base`, `test_forge_copia_deps`: 261 testes, verdes), com pasta pessoal e de estado descartáveis. A suíte e a mutação são as do CI, lidas pelo estado dos checks. Não rodei os outros nove módulos nem varredura de segredos local.
