---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-sem-compilado-velho
commit: 5d7348377ec744a3989dbaff3d6b40d90600bb02
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v052-mutante-sem-compilado-velho (PR 1812, E900.463)

Aprovado, sem achado. O diff faz o que a etapa pede e só isso: cada escrita de fonte na cópia ganha uma data própria, e o filho `python3 -I` deixa de aceitar o compilado de uma escrita anterior.

afrouxamento real: não

- ci: 5d7348377ec744a3989dbaff3d6b40d90600bb02 verde

## Sondas

## Parecer
Respostas às perguntas do brief:

- **Toda escrita de fonte na cópia passa pela gravação única?** Sim. A busca por escrita em `bin/forge-mutante` acha três pontos que gravam fonte: o mutante (`bin/forge-mutante:617`), a restauração do original (`bin/forge-mutante:1666`) e a cópia do trecho (`bin/forge-mutante:1306`). Os três chamam `gravar` (`bin/forge-mutante:589`). As outras escritas são registro e log. O checkout que monta a cópia usa o relógio, longe das datas do contador.
- **A data em contador é a menor correção?** Sim. O Python compara o segundo e o tamanho do fonte, então basta que o segundo nunca se repita na mesma cópia: um contador e uma função de três linhas. As variáveis de ambiente do Python não servem, porque o filho `-I` as ignora, e apagar os compilados a cada escrita pediria varrer a cópia. O ponto do trecho não precisava da data, já que nada é executado naquela cópia; passar por `gravar` ali é só uniformidade, a custo de uma linha.
- **Alguma spec antiga do `forge-mutante` pode mudar de veredito por causa da data?** Por leitura, não achei nenhuma. São 92 specs antigas, com 536 mutantes que miram `bin/forge-mutante`:
  - O trecho procurado de cada um aparece exatamente uma vez no arquivo, na base e no head: nenhum fica inválido pelo texto novo.
  - Nenhum dos módulos de teste que elas declaram lê a data da ferramenta mutada. Os dois que tratam de data, `tests/test_prazo_do_git_sem_veredito.py:62` e `tests/test_ferramentas_git_neutro.py:90`, só mexem na data dos próprios arquivos de brinquedo.
  - Resta a mudança que a correção busca: um mutante que saía vivo por compilado velho passa a rodar de verdade.
  - Isto é leitura, não execução: o CI do PR só roda a spec do diff, e as antigas rodam em fatias no diário.
- **Afrouxamento real?** Não, comparado com a develop. Nenhuma guarda, recusa, limite ou classe de veredito saiu ou mudou, e o veredito fica mais fiel. Em `tests/test_testes_tocados.py:715`, a lista esperada só ganha o módulo novo.

Também conferido:

- **Testes:** dois dos três forçam o mesmo tamanho e o mesmo segundo, sem depender do relógio, e exercitam o comportamento por um filho `-I` real. O primeiro ainda confere que o compilado foi gravado, para não passar no vazio. O terceiro confere que o trecho passa pela gravação única.
- **Mutantes declarados:** quatro, cobrindo os três pontos de escrita e a não repetição da data. O check de mutação da spec está verde no CI do head de código.
- **Tamanho e histórico:** 15 linhas novas na ferramenta, um comportamento só, com o teste commitado antes da correção. O fragmento do changelog está presente, e o PR traz medida e critério de reversão.

Provas: o CI do head de código terminou verde (suíte 1 a 10, mutação da spec do diff, instalação, verificações longas e catraca). Rodados aqui: `tests.test_mutante_compilado_velho` e `tests.test_testes_tocados.MapaCobreOQueOsTestesLeem`, 9 testes, verdes. A mutação local foi recusada por carga da máquina, numa tentativa: vale a do CI.
