---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: f1175a36af7978a15c3481f1f3a2c44d0799045b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1035 (PR 1993)

## Achados
- A1 (recomendado) bin/forge-copia:1840 · o desvio na conta do `varrer --enviadas --seco` não tem mutante declarado nem teste com PR mesclado nesse modo; sem ele, a conta não leria os objetos do PR, que só estão na pasta temporária. Visto na leitura, não reproduzido.

## Parecer
Aprovado. O ensaio dá o veredito da rodada real e não grava objeto nem ref na cópia. Li o diff inteiro contra a develop, não só o que mudou desde o parecer anterior.

### Achados do parecer anterior (head 7e47f17f1)
- **A1, fechado:** o `fim_do_item` roda dentro do ensaio, e o `forge-check vazio` recebe um PATH em que o único `git` é o temporário, com o desvio. Os dois casos da branch enviada sem PR (fica e sai) comparam o ensaio com a rodada real na mesma cópia.
- **A2, fechado:** a linha do `status` voltou a ser a da develop.

### A parada saiu
Não há no diff nada da parada: nem busca de processos, nem prazo, nem tratador geral de sinal. O `com_teto` é igual ao da develop. O único tratador novo é o do ensaio.

### O `git` temporário
- **Alcance:** o prefixo com o PATH trocado entra só na chamada do `forge-check vazio`, e só no ensaio. Na rodada real ele é vazio.
- **Dentro da chamada:** o `vazio` só chama `git`, sem `gh` nem outro programa; o `git` temporário devolve o PATH original antes de abrir o verdadeiro.
- **Falha:** se o `git` temporário não rodar, o `vazio` não responde sim e a cópia fica.

### O tratador de sinal
- Existe do início ao fim do ensaio; na saída, o tratador de antes volta. O sinal que quem chamou ignora segue ignorado.
- Apaga a pasta e encerra pelo mesmo sinal, com teste para SIGTERM, SIGHUP e Ctrl-C, no `limpar` e no `varrer`.

### O limite declarado é aceitável
Até a E900.1030, o git que sobrevive à ferramenta pode recriar a pasta temporária. Reproduzi com o git recebendo um pacote: ele falhou, deixou um resto pequeno na pasta temporária e nenhum arquivo novo na cópia. O objetivo do item se mantém, a ajuda e o PR dizem o limite, e na develop o mesmo git gravaria na própria cópia.

### Specs antigas
Cinco specs acompanham o texto novo do código. Numa delas, a guarda do `--entregues` sem o PR mesclado é provada por outro teste; o teste citado antes segue na suíte, sem mudança.

### Junção com a develop
Com 6435b0994cb6b2b3548c2bc5822642bf4af38316, o `git merge-tree` sai sem conflito.

## Provas
- `python3 -m unittest -q tests.test_copia_ensaio_e_sinal`: 14 testes, OK, em 16,7 s.
- A suíte e a mutação (seis specs do diff) são as do CI, verdes neste head; não rodei nenhuma das duas aqui.

afrouxamento real: não. Nenhuma cópia que ficava passa a sair; a busca do PR grava menos do que antes; nenhuma asserção saiu.

- ci: f1175a36af7978a15c3481f1f3a2c44d0799045b verde
