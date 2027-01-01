---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.51.4
branch: melhoria/release-0.51.4
commit: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: leva da 0.51.4 contra a main (release-0.51.4 E2.4, PR 2083)

**Aprovado, com uma recomendação não explorável.** Lido o diff de `hooks/`, `bin/`, `scripts/`, `tests/catraca.py`, dos workflows, do modelo de CI, das skills e dos agentes, e a seção 0.51.4 das notas, de origin/main (1d73657150a7acd00ebb8d63949c1ccd9116f353) até o `commit:`, mais o corpo do PR. Os 83 PRs da leva têm parecer de segurança próprio, aprovado; aqui se julga o conjunto.

- ci: 6d9ac2a5366d5d064fb185c2d71bf3b074ff8a94 verde

afrouxamento real: sim. Quinze PRs passam a aceitar algo que a 0.51.3 recusava, ou a conferir menos; a tabela abaixo traz cada um com a decisão. A marca em si não afrouxa nada. Dois pontos seguem em aberto com o dono e não são tratados aqui como decididos: o modelo de CI dos projetos (#2021) e a exceção à `R-QA` nos títulos da promoção (#2058).

## Gatilhos
Gatilhos: hooks, controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, `bin/forge-mutante`, `tests/catraca.py`), workflows e modelo de CI, promoção e fechamento, etapas que apagam cópias (`bin/forge-copia`).

## Achados
- A1 (recomendado) hooks/conformidade.py:3644 · não explorável: o `sed -n` que só lê um pedido conta como escrita se o caminho tem a letra `w`, e a recusa nova do #2044 o barra quando a linha cita a frase da decisão. Reproduzido; a 0.51.3 aceita. Correção: ler só o script do `sed`, não os arquivos.

## Sondas

## Regras afrouxadas da versão
Conferi cada decisão no registro do pedido da leva. Todas as citadas existem, com a data e o assunto que o corpo do PR diz.

| PR | O que passou a ser aceito | Decisão do dono | Cobre? |
|---|---|---|---|
| #2009 | endereço do repositório com e sem `.git` no fim, no registro de autoria | 30/12 07:55 | sim; o código só tira esse final |
| #2011 | texto do PR lido como a página o mostra, em duas formas visíveis | 30/12 14:54 | sim |
| #2013 | prova na parte arquivada vale para o leitor | 29/12 18:00 e 30/12 14:53 | sim; encerrado pelo #2025 |
| #2024 | o mesmo, nos outros leitores | 29/12 18:00 e 30/12 14:54 | sim; encerrado pelo #2025 |
| #2015 | envio só de parecer não repete a suíte do mesmo conteúdo | pedido de 30/12 11:51 e 30/12 14:54 | sim; dois detalhes (rodada ainda aberta, prova de até 10 commits atrás) não aparecem na fala dele |
| #2021 | no modelo de CI dos projetos, a junção não repete a suíte do mesmo conteúdo | pedido de 30/12 11:51 | **em aberto**: cobertura indireta, confirmação pedida |
| #2027 | três recusas da ferramenta de mutação que não eram falha de teste | 30/12 15:24, item 1 | sim |
| #2028 | o autor entrega sem esperar o CI | 30/12 15:24, item 2 | sim |
| #2034 | junção automática na develop, desligada por padrão | 30/12 15:24, item 4 | sim |
| #2038 | teste só renomeado, com o corpo igual | 30/12 15:24, item 7c | sim |
| #2040 | teste de orçamento conta só o tempo de processador | 30/12 15:24, item 13 | sim |
| #2045 | conferência prévia do nome do teste aceita mais nomes | 31/12 12:04 | sim |
| #2049 | sai a cópia cujo commit local está inteiro no servidor | 30/12 15:24, item 5 | sim |
| #2058 | na máquina, o autor roda só o teste do próprio item | 31/12 10:44 | sim para o teste local; a exceção à `R-QA` na promoção está **em aberto** |
| #2078 | a prova antiga sai do pedido para uma parte protegida, só pela ferramenta | 29/12 18:00 | sim |

Os dois pontos em aberto não abrem furo explorável e não seguram esta marca na develop. Precisam da resposta do dono antes do degrau em que pesam: o #2021, antes de a versão chegar aos projetos; a `R-QA`, nos títulos da promoção.

Não mudam contra a main: `docs/regras/`, `.githooks/`, `hooks/conformidade.json`, `hooks/hooks.json` e `docs/security/aceites/`. Em `tests/config.json`, só a unidade da contagem da versão (#2020).

## Como os PRs se juntam
Pela leitura do código, salvo onde digo que houve sonda.

- **Provas arquivadas (#2013, #2024, #2025, #2044, #2078):** a janela em que o leitor aceitava a parte sem guarda fecha dentro da própria leva. A ferramenta confere o resumo criptográfico, a contagem e o nome do pedido, e não apaga nada.
- **Hook e ferramenta (#2044, #2078):** a gravação pela ferramenta segue livre; a recusa nova vale só para a escrita direta. O efeito colateral em leitura é o A1.
- **Rede e configuração (#1998, #2005, #2022, #2026, #2039):** o proxy volta a vir do ambiente do usuário, mas o endereço é conferido à parte, e a config da cópia não entra na leitura. Sem resposta do servidor, a conferência recusa.
- **Cópias de trabalho (#1993, #2010, #2030, #2049):** a cópia sai só quando o conteúdo está inteiro num commit do servidor; na dúvida, fica. Perdem-se a mensagem e os nomes locais, como o dono aceitou.
- **Junção automática (#2034, #2042, #2050, #2056, #2075):** nasce desligada, o botão é guardado pelo hook, e o fechamento para quando não lê os checks exigidos ou a proteção. Ligada, ela ainda pede os três pareceres e deixa de fora o PR com o rótulo.
- **CI (#2015, #2021, #2047):** o reuso compara o conteúdo inteiro e, na dúvida, roda a suíte. O gatilho novo do Diário não dá token de escrita a PR de fora.
- **Menos prova local (#2028, #2058) com o reuso do CI (#2015):** o que o autor deixa de rodar fica com o CI, que a conferência da entrega e a junção seguem exigindo verde. Nenhum dos três dispensa a primeira rodada do código.
- **Selo e catraca (#2011, #2023, #2038, #2043, #2055, #2057, #2061, #2081):** os dois que aceitam mais (#2011, #2038) não desligam os que apertam. O título mudado depois do rótulo pede o rótulo de novo.

Não achei combinação que abra o que nenhum PR abre sozinho.

## Conferência dos pareceres da leva
Refeita por mim sobre o que cada uma das 83 junções trouxe, o #2082 incluído: 249 pareceres (83 de review, 83 de QA e 83 de segurança) e 5 de devops, todos com `contrato: 1`, `parecer: aprovado` e `commit:` na história do PR.

- Depois do commit revisado, os PRs só ganharam pareceres e junções da develop. O review e o QA do #1993 foram refeitos no head com o conflito resolvido; o de segurança é do commit anterior a essa junção, que só mexeu num arquivo de teste do PR.
- Alguns pareceres de mais de uma rodada mantêm, no texto, a linha do bloqueante antigo. Nos que abri, a rodada final o dá por fechado ou por limite declarado. É forma, não defeito aberto.
- Onze pareceres não trazem a linha escrita exatamente como `afrouxamento real:`. Nenhum é dos PRs da tabela, salvo o de QA do #2040, que declara o afrouxamento estreito com inicial maiúscula.

## Detalhe dos achados
**A1, severidade informativa, esforço P, dono: `tech-lead`.** A busca do comando de escrita do `sed` roda sobre todos os argumentos, também os caminhos. Num caminho com `w`, como o de uma cópia em `wt/` ou de uma pasta `workspaces/`, o pedaço depois da letra parece um destino e termina como um pedido.

Comparei a 0.51.3 e este head em pastas descartáveis, só entregando a linha ao hook:

| Linha | 0.51.3 | 0.51.4 |
|---|---|---|
| `sed -n` e `grep` da frase, caminho com `w` | aceita | recusa |
| a mesma, caminho sem `w` ou relativo | aceita | aceita |
| caminho com `w`, sem a frase na linha | aceita | aceita |
| `cat` e `grep` da frase, caminho com `w` | aceita | aceita |
| `sed` que de fato grava num pedido, com a frase | aceita | recusa, como devido |

Quem introduz é o #2044; a leitura larga do `sed` já existia e não tinha efeito aqui. Não bloqueia: o erro é para o lado da recusa, nada se perde, e a leitura sai pela ferramenta de leitura, pelo `grep` sozinho ou em duas chamadas. As notas e o `docs/hooks.md` dizem que ler segue livre; nesse caso ainda não é verdade. Fica para a versão seguinte.

## Notas e texto público
A seção 0.51.4 do `CHANGELOG.md` e o corpo do PR não descrevem furo aberto. Os limites citados no `docs/hooks.md` são os que os pareceres dos PRs já aceitaram como conhecidos. Fora de `changelog.d/`, a marca muda só o `CHANGELOG.md`, os dois `plugin.json` e `tests/pesos-d4.json`.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum pedido neste parecer.
- **Segredos:** nenhuma ocorrência das formas comuns de token e de chave privada nas linhas acrescentadas pela leva.
- **Lacuna:** as ferramentas de segredos, de dependências, de análise estática e de workflow não estão no PATH; a busca acima foi por padrão de texto.
- **Não verificado:** suíte e mutação à mão (valem as do CI no head, lidas pelos checks), a contagem da catraca contra a main que o corpo cita e a atualização de ponta a ponta entre as versões.
