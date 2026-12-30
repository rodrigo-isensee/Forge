---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: 6a97cac747e7fe1f5ee90ea4419060fcfe9dbe2f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1054 (PR 1993)

## Parecer
Aprovado, sem achado novo. É revalidação: li só o delta `f1175a36a..6a97cac74` em `bin/forge-copia`, no teste, na spec de mutantes e no fragmento do changelog. O que o parecer anterior aprovou não mudou.

### Achado do parecer anterior (head f1175a36a)
- **A1, fechado:** `test_enviadas_com_pr_mesclado_da_o_mesmo_veredito_nos_dois` põe o ramo vivo um commit além da cópia, só alcançável com os objetos do PR. Compara o `--enviadas --seco` com o `--enviadas --apagar` na mesma cópia e confere que o ensaio não grava nela. O mutante novo que tira o desvio dessa conta está em `tests/mutantes/v052-copia-ensaio-e-sinal.json`, e a mutação da spec está verde no CI.

### A opção do alternates está no lugar certo
- **Alcance:** a opção entra em `head_do_pr_mesclado`, que concentra a busca do PR, e vale nas três chamadas de rede da função, no ensaio e na rodada real. As contas de commits que vêm depois não consultam as refs do alternates.
- **Por que não no conjunto comum:** a criação da base de objetos clona com `--reference-if-able` e depende do comportamento padrão. Num repositório descartável, o mesmo clone com `--reference` ficou com 4 KB de objetos no padrão e 2944 KB com a opção: ele deixa de aproveitar os objetos locais e baixa tudo de novo.
- **Consistência:** é o mesmo valor que `bin/forge_pareceres.py` já usa. O comentário no código diz o motivo do lugar.
- **Veredito:** a opção só muda o que o git anuncia ao buscar, não o que a conta decide.

### A recusa com dois-pontos na pasta temporária
- Sai 2, sem nada na saída padrão, antes de avaliar qualquer cópia, no `limpar` e no `varrer`; a mensagem diz a correção.
- Lê a mesma `tempfile.gettempdir()` que o ensaio usa para criar a pasta, então a conferência e o uso não divergem.
- A rodada real não passa por ela. Dois mutantes declarados cobrem os dois lados da condição.

### Ajuda e changelog
A ajuda diz a recusa e o limite da pasta de objetos sem escrita; o fragmento do changelog diz a recusa.

### Junção com a develop
Com 1fb8d59926988a5947a5658b9f87210884cfef26, o `git merge-tree` sai sem conflito.

## Provas
- `python3 -m unittest -v tests.test_copia_ensaio_e_sinal`: 17 testes, OK, em 19,3 s.
- A suíte e a mutação (seis specs do diff) são as do CI, verdes neste head; não rodei nenhuma das duas aqui.

afrouxamento real: não. Nenhuma cópia que ficava passa a sair: a opção só restringe a busca do PR, a recusa só acrescenta uma parada ao ensaio, e nenhuma asserção nem mutante saiu.

- ci: 6a97cac747e7fe1f5ee90ea4419060fcfe9dbe2f verde
