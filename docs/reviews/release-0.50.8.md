---
tipo: review
contrato: 1
pedido: release-0.50.8
branch: melhoria/release-0.50.8
commit: 60e9574f87da562cc9ce6bbffd1feefb722b6901
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: leva da 0.50.8 contra a main (release-0.50.8 E2.1)

Lido: `origin/main..60e9574f`, com a main em b189aec35c644700008e3a5784baa34a0d0d1d3d. São 21 PRs novos para a main e os commits da marca. Cada PR já tem parecer próprio; aqui se julga o conjunto. O diff de `agents/`, `skills/`, `bin/` e `scripts/` foi lido inteiro, com as linhas tiradas dos testes que já existiam.

## Achados
- A1 (recomendado) bin/forge-voltar-versao:137 · Reproduzido: o #1810 escapa o caractere de controle na lista dos mantidos, mas a lista do que ficou fora do registro, do #1784, imprime o nome cru (S1). A linha 161, dos arquivos novos, tem a mesma forma (lida). Usar `mostrar` nas duas.

## Sondas
- S1 · volta com arquivo de nome `a<ESC>[31mb` só no ponto de retorno · espera: nome escapado na lista · obtido: o ESC sai cru
- S2 · volta com arquivo escondido e mudado, arquivo só do ponto e filtro na config, juntos · espera: escondido intacto, só o de antes no registro · obtido: o esperado, código 0
- S3 · volta sem nada a registrar, com um arquivo escondido e mudado · espera: arquivo intacto, de volta à develop · obtido: o esperado, código 0
- S4 · volta com o checkout esparso e arquivo de fora do cone reescrito à mão · espera: recusa sem mudar nada · obtido: código 1, nada mudado

## Parecer
Aprovado. Nenhum bloqueante na leva nem na marca; o recomendado não segura a versão.

### Como os PRs se juntam
- **`forge voltar-versao` (#1784, #1808, #1810):** é onde mais PRs mexem no mesmo trecho. A conferência recusa a mudança que o git vê, a cópia poupa a que ele não vê, e o registro só leva o que o projeto tinha antes. As três proteções valem juntas (S2 a S4). Só o escape do nome ficou pela metade (A1).
- **`forge atualizar` e `forge-upgrade` (#1779, #1787, #1806):** as duas formas da recusa usam a lista com nome escapado, e o aviso do submódulo já sai escapado do `forge-upgrade`.
- **`forge-vigiar-ci` (#1780, #1792, #1813):** somam recusas. O #1813 separa a causa do manifesto que o #1792 juntava numa mensagem só. Nenhum caminho novo leva a `fim=verde`.
- **`suite-partes.py` (#1781, #1804):** o estouro na descoberta usa o mesmo encerramento que o #1804 tornou tolerante ao `/proc` ilegível, e a parte sai vermelha nos dois casos.
- **`forge-mutante` (#1788, #1812):** trechos separados, sem efeito de um no outro.
- **`forge-abrir-pr` (#1789, #1809):** só texto da falta; as recusas são as mesmas.

### Marca (lida por inteiro)
- Contra a develop em 6d5ad1f5 mudam só o `CHANGELOG.md`, as duas `plugin.json`, os 21 fragmentos apagados e `tests/mutantes/release-0.50.8.json`. Nenhuma linha de código.
- As 22 entradas dos fragmentos estão na seção 0.50.8, e o resto do `CHANGELOG.md` não mudou (comparado por script). A 23ª é a nota do limite de 60 s, que faltou na 0.50.7, como o corpo diz.
- O mutante é só o que a catraca pediu: um, no operando `fora` da condição em `bin/forge-voltar-versao:150`. O teste que o derruba já existia. A mutação do CI passou, e a catraca contra a main não acusa mais a guarda.

### Corpo do PR 1814
- A lista traz os 21 PRs do git, sem falta nem repetição, e os 21 estão no texto das regras (comparado por script). Nenhum tem o rótulo `afrouxa-regra` no GitHub.
- A tabela das regras afrouxadas bate com o diff. A contagem de 355 linhas acrescentadas e 74 removidas também.
- Os testes com valor esperado trocado têm motivo. Os 18 casos que a catraca aponta são os das quatro primeiras linhas da tabela, e em todos a recusa, ou a cópia que fica, segue exigida.
- Falta citar uma troca que a catraca não aponta: a lista `ESPERAM` de `tests/test_esperar_estado.py` ganhou os dois agregadores do #1790. É ampliação coerente com a linha dele na tabela das regras, e dois testes novos seguram os nomes parecidos.
- As seis specs antigas de mutantes que mudaram, que o corpo diz não ter relido, foram lidas aqui: as trocas acompanham o código novo, e nenhum mutante saiu.

## Regras afrouxadas da versão
- afrouxamento real: não

A leva não toca `hooks/`, `.github/`, `.githooks/`, `docs/regras/` nem `tests/config.json`. O PR para a main não precisa do rótulo `afrouxa-regra`.

| PR | Onde | O que muda | afrouxamento real |
|---|---|---|---|
| #1808 | `bin/forge_versoes.py` | a volta não roda o filtro do projeto na conferência; recusa dois casos a mais e aceita dois que não são mudança | não; não é regra protegida |
| #1784, #1810 | `bin/forge-voltar-versao` | conclui com o checkout esparso; registra menos e não copia por cima do escondido | não; aperta |
| #1790 | `skills/esperar-estado/` | o laço para quando só falta o parecer ou o rótulo; o código 3 segue sem dizer aprovado | não |
| #1780, #1792, #1813 | `bin/forge-vigiar-ci` | erro onde havia verde, vigia sem o piso ou leitura presa | não; aperta |
| #1788 | `bin/forge-testes`, `bin/forge-mutante` | prazo do git estourado sai 2, com motivo | não |
| #1781, #1804 | `scripts/suite-partes.py` | o prazo cobre a descoberta e o `/proc` ilegível | não; aperta |
| #1791 | `bin/forge-fechar` | muda o comando sugerido, que não mostra a mudança só de dentro do submódulo; a cópia segue retida | não |
| #1783 | quatro arquivos de `agents/` | o revisor para no commit, como a receita já mandava | não |
| #1779, #1782, #1785, #1786, #1787, #1789, #1806, #1809, #1812 | textos, dica de instalação e data dos arquivos do mutante | nenhuma recusa sai | não |

### Testes e CI
- ci: 60e9574f87da562cc9ce6bbffd1feefb722b6901 verde
  Run 51940592178: suíte 10/10, instalação, mutação da spec do diff, passos e verificações longas em pass; catraca em pass (run 51940592132). É contra a develop.
- Catraca contra a main, `--modo regras`, rodada aqui: rc 0, só com os 18 avisos de valor trocado.
- O mutante da marca não rodou aqui: a máquina estava acima do teto e a ferramenta recusou. A prova é a mutação do CI.
- Não verificado: suíte à mão, e `forge atualizar` e `forge voltar-versao` de ponta a ponta entre a 0.50.7 e a 0.50.8 (as sondas usam repositório de brinquedo, com a troca do plugin simulada).
