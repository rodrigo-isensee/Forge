---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-classes-de-fonte
commit: 709aa9bb31e15528ae3fbe3783997da2350a316b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: o corte local mantém as classes que varrem a fonte (PR 1918, E900.565)

Sem achado. O diff só acrescenta classes ao plano local cortado e não toca o CI, guarda nem lista protegida.

- ci: 709aa9bb31e15528ae3fbe3783997da2350a316b verde
- afrouxamento real: não; o plano local só cresce, a suíte inteira segue exigida no CI e nenhum controle fica mais fraco

## Gatilhos
Gatilhos: nenhum

## Achados

## Sondas

## Detalhe dos achados
- **O plano não perde teste.** `bin/forge-testes:1023` só une (`|=`) as classes ao plano já montado, depois do cálculo das vagas do limite, e não tira vaga de nenhum módulo. Comparei o `corte_local` da base com o do head, na mesma árvore, em 54 diffs (amostra dos arquivos versionados, combinações com testes, o diff do próprio PR, vazio e inexistente): 0 perderam teste, 36 cresceram, só com as quatro classes.
- **A classe só fica de fora sem perda.** `bin/forge-testes:543` a dispensa quando o módulo inteiro já está no plano ou quando ela não existe. Classe renomeada não some em silêncio: `test_as_quatro_existem_no_repositorio` reprova.
- **O CI segue com a suíte inteira.** O diff não toca `.github/`, `scripts/suite-partes.py` nem `scripts/suite-paralela.py`, e nenhum deles usa o `forge-testes`. As dez partes da suíte rodaram e passaram no head revisado (`.github/workflows/ci.yml:390`).
- **Guardas e listas intactas.** Nenhum dos quatro arquivos do diff está em `PROTEGIDOS` (`tests/catraca.py:48`) nem é `tests/config.json`, regra ou hook; `PASTAS_VARRIDAS`, `VARREDURAS` e `LIMITE_LOCAL` não mudam de valor.
- **Superfície.** Os nomes das classes são constantes do código; o caminho do diff só escolhe se entram e não chega à linha de comando. Sem segredo, dependência, rede nem custo novo.

## Riscos aceitos e ferramentas
Nenhum risco a aceitar. Usados: leitura do diff, comparação local base e head, e `tests/test_forge_testes_corte_barato.py` (15 testes, verdes). A suíte e a mutação são as do CI, lidas pelo estado dos checks. Não rodei varredura de segredos local; li o diff inteiro e não há segredo.
