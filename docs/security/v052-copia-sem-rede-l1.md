---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-sem-rede-l1
commit: 4a036fde7ed1577b2e2ba38318a3afa43a2e27bf
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, corte L1 da cópia sem rede (PR 2090, E900.1743 e E900.1752)

**Rodada 2 (E900.1752): aprovado.** Os dois bloqueantes da rodada 1 estão resolvidos, com prova. Delta lido: `1caafe32e..4a036fde7` (5 commits).

- afrouxamento real: não. O delta não toca regra, hook nem `tests/config.json`; nenhuma recusa saiu, e entrou mais uma (destino trocado no meio sai com 1).
- CI do `commit:` verde: as 10 partes da suíte, instalação, catraca e as 9 specs de mutação do diff. Pendente só `bateria (espera parecer)`.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-copia`, arquivo sensível da catraca).

## Achados
- A3 (recomendado) bin/forge-copia:3414 · não explorável: quem troca o nome já escreve com a mesma permissão. Sem rede, resolvido: o switch usa a pasta aberta. Com rede, ele segue pelo nome, como antes deste PR.
- A4 (recomendado) bin/forge-copia:3215 · não explorável: pede escrita na base, que o sandbox nega. Conteúdo de arquivo alterado na base depois da conferência chega à cópia, com e sem rede. Sem mudança no delta.
- A5 (recomendado) bin/forge-copia:3414 · não explorável: o ambiente é o de quem chama. O switch herda a config global, e um filtro dela roda na cópia, com e sem rede. Sem mudança no delta.
- A6 (recomendado) bin/forge-copia:177 · não explorável: sem ganho de permissão. O texto promete mais que o código: com o nome trocado durante o clone local, o git ainda pode gravar duas linhas de log pelo nome (S4); sai 1. Ajustar a frase.

## Sondas
- S1 · sem rede, base conferida; `alheio` gravado no destino logo antes do `clone --shared` · espera: sai 1 e `alheio` fica · obtido: sai 1, `alheio` fica, e a saída diz que a pasta fica
- S2 · sem rede; destino trocado por link para outro repositório logo antes do `clone --shared` · espera: sai 1 e o de fora intacto · obtido: sai 1, de fora intacto
- S3 · o mesmo, logo antes do `set-url`, da leitura do origin, da procura da ref e do `switch` · espera: sai 1 e o de fora intacto · obtido: sai 1 nos quatro, de fora intacto
- S4 · destino trocado por link para outro repositório com o git do clone local já rodando, 9 rodadas · espera: sai 1 e o de fora intacto · obtido: sai 1 nas 9; em 1, mudaram dois arquivos de log do de fora
- S5 · parada por sinal antes do `set-url`, com o destino já trocado por link · espera: nada apagado fora · obtido: nada apagado fora, e o link fica

## Detalhe dos achados
**A1 fechado.** Quando o clone local falha, `criar` usa `desfazer(git_falhou=True)`, e o arquivo alheio fica (S1). Teste `test_arquivo_alheio_que_entra_antes_do_clone_local_fica`, com mutante.

**A2 fechado.** Clone, `set-url`, leitura do origin, `switch` e gravação dos hooks vão pela pasta aberta, e o nome é conferido de novo antes do `criei` (S2, S3). Testes `test_destino_que_vira_link_no_meio_nao_escreve_fora` e `test_destino_que_vira_link_para_pasta_vazia_nao_recebe_o_clone`.

**A6** · severidade informativa · esforço P · dono: `tech-lead` autor. No meio do clone, parte da escrita do git ainda sai pelo nome; a causa provável, não conferida no código dele, é o git trocar a pasta corrente pelo caminho absoluto dela. Se for isso, a forma testada na rodada 1 (fd herdado) tem o mesmo limite. Por que não bloqueia: a janela é curta, o comando sai com 1, nada foi apagado fora e quem troca o nome já escreve ali. Correção mínima: dizer, em `bin/forge-copia:177`, `bin/forge-copia:3204` e no fragmento do changelog, que a garantia vale para a troca entre um comando do git e outro.

## A pasta aberta por `/proc/<processo>/fd/<n>`
- **Segura a troca antes de cada comando: sim.** O caminho leva à pasta aberta, não ao nome dela; conferido nos pontos de S2 e S3.
- **Outro processo: lido certo.** O número é o do processo da ferramenta, fixado antes de abrir o git, e ela espera cada git terminar com a pasta aberta. Rodei a ferramenta como processo separado, com a rede cortada: saída 0, origin na URL, commit da base, `fsck` sem erro, e nenhum arquivo do `.git` da cópia guarda o caminho de `/proc`.
- **CI: verde**, com os testes que usam o caminho de verdade.
- **Sem `/proc`: falha fechado.** Simulado com um caminho que não existe: o git não entra na pasta, e o comando sai com 1, sem cópia.

## Limites declarados pelo autor
- **Link trocado depois da conferência final sai 0: não bloqueia.** A cópia já nasceu inteira na pasta criada, e os hooks vão pela pasta aberta (repositório de fora intacto nas sondas). A união de blocos e o `--instalar` seguem pelo nome, como já ocorre com rede.
- **Parada por sinal no meio do clone apaga o conteúdo da pasta: não bloqueia.** É o comportamento que já existe com rede, só alcança a pasta criada ou aberta vazia e travada pelo comando, e fora dela nada é apagado (S5). Um arquivo alheio gravado ali nesse intervalo se perde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do delta, `tests.test_forge_copia_local` (26 testes verdes aqui) e sondas em repositórios temporários, sem rede. Varreduras de segredo, análise estática e workflow não estão no PATH: lacuna; o delta não toca workflow nem dependência.

## Rodada anterior (E900.1743, commit 1caafe32e): reprovado
Mantida como registro; vale a rodada 2. Os números de linha são os daquele commit.

**Reprovado**, por dois bloqueantes de correção pequena, os dois sobre o destino. A fonte (base conferida, nunca o principal) segue o desenho.

- afrouxamento real: não. Nenhuma regra, hook, `tests/config.json` nem recusa existente sai; o modo novo só entra depois da falha da rede e só com a base conferida.
- CI do `commit:` vermelho: partes 2/10 e 8/10 da suíte e, por elas, a `bateria`. As duas specs de mutação do diff passaram.

### Rodada 1: Gatilhos
Gatilhos: controle do Forge (`bin/forge-copia`, arquivo sensível da catraca). O diff muda de onde a cópia lê objetos e refs e o que ela apaga.

### Rodada 1: Achados
- A1 (bloqueante) bin/forge-copia:3409 · reproduzido (S1): o arquivo de outro processo que entra no destino antes do clone local é apagado. O git recusa a pasta ocupada, e o desfazer apaga o conteúdo; com rede, o arquivo fica. O desenho pede sair com 1 sem apagar.
- A2 (bloqueante) bin/forge-copia:3214 · reproduzido (S2, S3): o clone local e o set-url usam o nome do destino, não a pasta aberta. Com o nome trocado por link no meio, o comando grava fora dela; em S3 ainda sai com 0. O brief exige que isso não ocorra.
- A3 (recomendado) bin/forge-copia:3407 · não explorável: quem troca o nome já escreve com a mesma permissão. O switch também usa o nome e cria a branch no repositório para onde o link aponta; com rede, igual. A correção do A2 serve aqui.
- A4 (recomendado) bin/forge-copia:3206 · não explorável: pede escrita na base, que o sandbox nega. O conteúdo de arquivo alterado na base depois da conferência chega à cópia, com e sem rede, e a saída é 0; só o commit alterado é recusado.
- A5 (recomendado) bin/forge-copia:3407 · não explorável: o ambiente é o de quem chama. O switch herda a config global, e um filtro dela roda na cópia, com e sem rede. O clone local não herda nada.

### Rodada 1: Sondas
- S1 · sem rede, base conferida; `alheio` gravado no destino logo antes do `clone --shared` · espera: sai 1 e `alheio` fica · obtido: sai 1, "apaguei a cópia", `alheio` apagado
- S2 · sem rede; destino trocado por link para uma pasta vazia de fora logo antes do `clone --shared` · espera: sai 1 e a pasta de fora segue vazia · obtido: sai 1, e a pasta de fora fica com um `.git`
- S3 · sem rede; destino trocado por link para outro repositório logo antes do `remote set-url` · espera: sai 1 e o outro repositório intacto · obtido: sai 0, origin regravado e branch `melhoria/x` criada no outro repositório

### Rodada 1: Detalhe dos achados
**A1** · severidade baixa (perda de arquivo alheio numa janela curta) · esforço P · dono: `tech-lead` autor. É o mesmo defeito do A1 do code review, reproduzido aqui em separado. Correção mínima: com rc diferente de 0 no clone local, usar `desfazer(git_falhou=True)`, como no ramo da rede. A falha da conferência depois de um clone com rc 0 segue apagando. Para o git morto no teto, que não limpa, a saída diz o que ficou.

**A2** · severidade baixa: dentro do sandbox, quem troca o nome já tem a mesma escrita, então não há ganho de permissão; bloqueia por ser exigência escrita, com falha provada em duas chamadas novas deste PR · esforço P · dono: `tech-lead` autor. A conferência de `bin/forge-copia:3210` vem depois do clone e antes do set-url, e por isso não cobre nenhum dos dois. Correção mínima: rodar os dois git na pasta já aberta (`-C /proc/self/fd/<fd>`, com o fd herdado pelo git, e `.` como destino do clone) e, antes de entregar, conferir de novo com `mesma(criada.real, ".", criada.fd)`; se não for a mesma, sair com 1. Conferi a forma numa pasta descartável: com o nome trocado por link, o clone e o set-url gravaram na pasta aberta, e a de fora ficou vazia. Apagar fora não ocorreu nas sondas: o desfazer vale pela pasta aberta (S2 e a variante com a pasta de fora ocupada: nada apagado nela).

**A3, A4 e A5** já existem no clone pela rede; este PR não os cria. A3 sai junto com o A2. A4: a barreira do desenho é a base não ser gravável no sandbox, e `bin/forge-copia:3174` recusa a que for; conferir o conteúdo a cada cópia é decisão de desenho, pelo custo. A5: se a intenção é ambiente limpo também no switch, muda os dois caminhos e pede decisão de desenho.

### Rodada 1: Bloqueantes do desenho, um a um
- **A1 do desenho (revisão e D2 sem rede): atendido.** `bin/forge-copia:3190` recusa os dois antes de qualquer clone local, com saída 1 e sem pasta; teste `test_revisao_e_d2_saem_1_sem_pasta`. É o único bloqueante daquele parecer.
- A2 do desenho (recomendado, variável que troca a fonte): respeitado; a fonte sai da pasta de estado e da URL.
- A3 do desenho (recomendado, origin na base se algo falha no meio): atendido. O set-url está dentro da conferência, a URL é lida de volta e, pela leitura, a parada por sinal passa pelo desfazer.

### Rodada 1: Hook, filtro, configuração e objeto
- **Da base: nada rodou.** Com hooks, fsmonitor, filtro e programa de empacotamento plantados na base, nenhum rodou, e a config da cópia saiu só com chaves da lista permitida.
- **Do ambiente:** o clone local não herda nada. O switch herda (A5).
- **Objeto alterado:** commit alterado é recusado com saída 1; conteúdo de arquivo alterado, não (A4).

### Rodada 1: As duas diferenças apontadas pelo autor
1. **Origin fora do GitHub, sem rede, sai com 1: respeita o desenho, que não muda.** A classe `url` do critério de parada já exclui esse modo, e a base desses origins recebe as refs do principal, que o R0 não aceita como fonte.
2. **Pasta criada e travada pelo comando, reusada se vazia: respeita a intenção, e o texto do desenho precisa mudar.** O texto recusa todo destino que exista depois da falha; como o comando cria a pasta antes do clone, a regra literal recusaria sempre. "A mesma pasta, ainda vazia" protege o mesmo, desde que A1 e A2 sejam corrigidos, porque a conferência e o clone não são um passo só. Dono do texto: `software-architect`.

### Rodada 1: Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, `tests.test_forge_copia_local` (20 testes verdes aqui) e 14 sondas em repositórios temporários, sem rede. Não sondado: caminho de hooks trocado por variável de ambiente (o hook do Forge recusou a sonda, e ela não foi refeita); pela leitura, o switch herda o ambiente, como em A5. As varreduras de segredo, análise estática e workflow não estão no PATH: lacuna; o diff não toca workflow nem dependência.
