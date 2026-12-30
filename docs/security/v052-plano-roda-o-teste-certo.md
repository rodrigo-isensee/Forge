---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-plano-roda-o-teste-certo
commit: 395a35d81fde0cde82c42b9b9032413a4a5dd041
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: o plano de testes roda o teste certo (PR 2008, E900.1122)

Aprovado, com uma recomendação de severidade baixa. Nenhuma prova exigida deixa de ser pedida, e caminho com nome estranho não vira comando nem opção.

- ci: 395a35d81fde0cde82c42b9b9032413a4a5dd041 verde
- afrouxamento real: não; o plano local só cresce nos arquivos comparados, a suíte inteira segue exigida no CI e nenhum controle protegido muda (a exceção de nome do A1 só afeta o plano local)

## Gatilhos
Gatilhos: nenhum

## Achados
- A1 (recomendado) bin/forge-testes:534 · não explorável: `.+` não casa quebra de linha, e `[^/]+` casava: o `.py` da raiz de `tests/` com quebra de linha no nome perde as varreduras no `--afetados` (base 7 itens, head 0; reproduzido). O CI roda a suíte inteira. Correção: `(?:[^/]+/)*[^/]+\.py`.

## Sondas

## Detalhe dos achados
- **A1, severidade baixa, esforço P, dono: autor do PR.** O envio lê os nomes separados por nulo (`.githooks/pre-push:299`), então o nome chega cru ao plano. O plano do diff sem `--afetados` segue na suíte completa para esse nome. Não há ganho para quem ataca: os testes locais no envio são opcionais, e o CI não usa este plano.
- **Nenhuma prova exigida some.** Carreguei o script da base (1e35fd51) e o do head sobre a mesma árvore e comparei o plano efetivo do envio (custo, limite e corte incluídos) e o do caminho pedido, com e sem a lista de sem mapa. Em 777 arquivos, um a um (`bin/`, `scripts/`, `hooks/`, `.githooks/`, `.github/`, todo `.py` de `tests/` e 60 specs), 0 perderam teste. Em 245 pares com um dos quatro arquivos tocados pela regra, 0 perderam.
- **O arquivo sem regra segue na suíte completa no diff.** A consulta a `LEITORES_FORA_DO_MAPA` (`bin/forge-testes:510`) vem depois dos dois retornos de suíte completa. Leitor renomeado também cai na completa.
- **O CI não depende do plano.** O diff não toca `.github/`, e nem os workflows, nem os scripts da suíte, nem `tests/catraca.py` citam o `forge-testes`.
- **Nome estranho.** Com `--listar`, passei nomes com substituição de comando, ponto e vírgula, começo de opção e quebra de linha, e um caminho fora do repositório. Nenhum foi executado nem lido como opção, e o de fora foi recusado. O caminho só escolhe constantes do código (`bin/forge-testes:537`); os processos recebem lista de argumentos, sem shell.
- **Superfície.** Sem segredo, dependência, rede nem custo novo no diff.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff, comparação local e `tests/test_plano_roda_o_teste_certo.py` (8 testes, verdes). A suíte e a mutação são as do CI, lidas pelo estado dos checks. Não comparei combinações de três ou mais arquivos, nem todas as specs, nem todos os pares. Não rodei varredura de segredos local; li o diff inteiro.
