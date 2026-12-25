---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-indice-cego
commit: c07ae05c9865e842a7fb378a2203020b434dc5a5
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, limpeza que lê as marcas do índice (E900.131, PR 1749)

**Veredito:** aprovado, sem achado. **Afrouxamento real: não.** O diff de `bin/forge-copia` só acrescenta dois motivos para a cópia ficar (`bin/forge-copia:1179-1186`); nenhum motivo que já existia saiu, e nada que ficava na develop passa a sair.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

## Achados

## Sondas

## O que foi conferido
Sondas em repositório de brinquedo, com pasta pessoal, registro e remoto temporários, no head e na develop `f6eebbd41eb9`.

1. **Casos do estudo (C1 a C6 e C10).** Nove montagens (C5 e C6 têm duas cada), em clone e worktree, por quatro caminhos: `limpar`, `varrer --apagar`, `varrer --enviadas --apagar` e `varrer --apagar --entregues`.
   - No head, todas as cópias com mudança escondida ficaram, nos quatro caminhos.
   - A cópia limpa de controle saiu nos quatro, em clone e worktree: a sonda não passa à toa.
   - Na develop, C1 a C5 foram apagadas nos quatro caminhos, e C6 e C10, só no `limpar`. Nos três modos do `varrer`, C6 e C10 já ficavam, pela config e pelo submódulo no índice.
   - `--enviadas` e `--entregues`, sem teste próprio no PR, usam a mesma `sujeira` e foram medidos aqui.
2. **Falha do `ls-files`.** Erra para o lado de guardar: com código de saída 128, 127, 1 e morte por sinal, simulados, a cópia ficou no `limpar`, no `varrer --apagar` e no `--enviadas`. No `--entregues`, visto só por leitura: é a mesma função.
3. **Janela entre a checagem e a remoção.** Resta no `limpar`, e não é pior que na develop em efeito.
   - `varrer`: a conferência se repete depois da troca de nome; a marca posta com edição logo antes da troca foi vista, e a cópia ficou (medido no `--apagar` e no `--enviadas`).
   - `limpar`: a janela curta entre a última conferência e a remoção já existia e segue. A leitura nova é o último passo da conferência e soma o tempo de um comando (0,07 s num clone com 11.097 arquivos); em troca, a marca posta depois do `status` passa a segurar a cópia (`test_marca_posta_depois_do_ultimo_status_fica`).
4. **Programa da cópia.** A leitura nova não roda nenhum: com filtros, conversores, monitor de arquivos, paginador, apelido e ganchos hostis na cópia, o comando com a blindagem de `bin/forge-copia:145` não acionou a isca e não regravou o índice. O controle sem blindagem acionou a isca.
5. **Mensagem.** O nome do arquivo sai escapado (`!r`), e nome com quebra de linha não imita marca, pelo `-z` (`test_c16_nome_com_quebra_de_linha_que_imita_a_marca_sai`).

**Custo aceito, sem risco de segurança:** cópia com a marca e sem mudança, ou com sparse-checkout, também fica. O custo é disco, e a recusa diz como tirar a marca.

## CI e mutação
No head `c07ae05c9865e842a7fb378a2203020b434dc5a5`: a suíte (10 partes), a instalação e a catraca passaram. O job `mutação (specs do diff)` de `tests/mutantes/v052-limpar-indice-cego.json` passou; ele reprova com mutante sobrevivente, e a spec cobre cinco guardas: marca minúscula, marca `S`, falha do `ls-files`, devolução do motivo e separação pelo `-z`. O autor não os rodou localmente; a prova é a do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. O que o PR declara fora do item continua fora e não piora com ele. Ferramentas: leitura do código, git 2.53.0 e sondas locais; a suíte e a mutação não rodaram aqui.
