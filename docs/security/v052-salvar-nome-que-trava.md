---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-salvar-nome-que-trava
commit: 626ff89b1a52aa1d0aac398f1f4a198c302e196f
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 E900.242 (PR 1767, nome que o git recusa não derruba o salvamento)

Gatilhos: controle do Forge (`hooks/salvar.py`, que roda fora do sandbox sobre cópia escrita por agente).

## Afrouxamento real
**Não.** O filtro novo (`hooks/salvar.py:158`) só tira caminhos da lista já limitada ao escopo, nunca acrescenta. A lista de configuração permitida, as opções fixas do git, o escopo, a leitura literal dos nomes e a exclusão dos repositórios aninhados não mudaram. O que está no disco e continua na lista segue passando pelo `add`, que recusa o caminho atrás de link; a exceção dos aninhados do índice é a mesma de antes.

## Respostas
Comparei a develop com o head em repositórios descartáveis: 8 montagens dirigidas, 856 sequências geradas e mais 319 concentradas no ignorado retirado do índice.

1. **O hook grava o que não devia?** Não, em nenhuma sequência: nada de fora do escopo, nada de fora da cópia e nenhum ignorado retirado entrou em commit. Onde a develop já salvava, a árvore e o índice do head saíram iguais aos dela.
2. **Algum trabalho deixa de ser salvo sem aviso?** Não por causa desta mudança. Quando sobrou mudança do escopo, a linha do `salvar.log` disse quantos caminhos ficaram de fora, inclusive sem commit (`hooks/salvar.py:188`, `:190`, `:200`, `:206`). O que o git ainda recusa segue como erro no `erros.log`.
3. **Os ataques da lista estão cobertos?** Sim, ou ditos como fora do corte. Com teste em `tests/test_salvar_git_neutro.py`: casos 1, 3 e 5 (`:260`), 2 (`:273`), 4 e 5 (`:281`), 6 (`:293`), e os controles 8, 11 e 15 (`:311`); o 7 já tinha teste (`:229`). A própria lista dispensa teste novo para o 9, o 10 e o 16. O 12, o 13 e o 14 estão como limite na descrição do PR.
4. **As leituras novas do git seguem protegidas?** Sim. A leitura do índice (`:139`) e a pergunta dos ignorados (`:170`) passam por `git_da_copia`, com as opções fixas, o ambiente limpo e o prazo comum. A pergunta só sai com lista não vazia, com `--` antes dos nomes, e saída diferente de 0 é erro.
5. **Os testes seguram as guardas?** Sim. As duas specs de `tests/mutantes/` cobrem cada condição do filtro, a volta com lista vazia, a contagem no log e a lista filtrada no commit; os dois jobs de mutação do CI estão verdes.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 27 testes do arquivo mudado, OK, e as sondas acima. Conferi que elas detectam defeito: com o commit levando a lista sem filtro, acusaram 65 vezes em 67 sequências; sem o aviso no log, 32 vezes em 106. Não medidos: o hook inteiro com transcrito de verdade nas sondas, arquivo sem permissão de leitura e troca do disco entre a leitura e o commit. Suíte e mutação: só no CI. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: 626ff89b1a52aa1d0aac398f1f4a198c302e196f verde
