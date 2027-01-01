---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-so-teste-do-item
commit: d4986c1c11ca11377f0570595ebee255623edcae
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: o brief manda o autor rodar só o teste do próprio item (v052, E900.1518)

PR 2058. Base 97dde4b573df412c7276378ef0d5b76af6a52b9c. A primeira rodada leu o head a85c0cb4b30018ed78eb8cd9233170b742190f6e; a revalidação no head novo está no fim, em "Revalidação".

- ci: d4986c1c11ca11377f0570595ebee255623edcae verde

afrouxamento real: sim, só antes do CI. (1) O autor deixa de rodar na máquina os testes afetados, os de tamanho de texto e a conferência dos achados recorrentes. (2) Por consequência, a conferência da entrega deixa de repetir na máquina os dois últimos, que ela reexecutava por estarem no brief. O que barra a junção não muda. O item 1 é o que a decisão do dono de 31/12 10:44 autoriza, e o item 2 é efeito direto dele; a de 31/12 10:48 mantém a suíte inteira no CI, em toda rodada.

**A trava está certa.** O que saiu do brief segue obrigatório no CI antes de juntar, e nenhum controle de junção mudou. A revalidação da volta pode se limitar ao que mudar.

## Gatilhos
Gatilhos: nenhum da lista no diff; parecer pedido pelo brief, porque a mudança é numa ferramenta de controle do Forge (`bin/forge-check`).

## Achados

## Sondas

## Detalhe dos achados

### A1 (fechado na revalidação)
- Evidência: `conferir_provas` (`bin/forge-check:13583`) reexecuta na cópia da branch cada prova `cmd` do brief que a lista de `scripts/reexecutar-provas.py:45` permite. As provas de tamanho de texto e dos achados recorrentes têm a forma permitida; a dos testes afetados não tem e já não era repetida.
- Efeito na etapa `codigo`: nenhum buraco. A mesma conferência exige o CI do PR verde no head entregue (`bin/forge-check:13776`), com as dez partes da suíte em pass, uma a uma (`JOBS_DO_AGREGADOR`, `bin/forge-check:13539`).
- Efeito na etapa `pr` (junção): a conferência não lê o CI nessa etapa, então o tamanho de texto deixa de ser visto ali. Quem o cobra é o check exigido para juntar.
- Caminho de ataque: nenhum. Quem envia erro nesses testes para no check exigido `bateria`. Severidade: informativa. Esforço: P. Dono: `tech-lead`.
- Correção mínima: uma frase no corpo do PR. Não pede mudança de código.

## Cada teste retirado do brief, no CI
Lido nas anotações de tempo das dez partes da suíte, no run do head da primeira rodada (700 unidades). A parte só publica a anotação quando passa.

| Saiu do brief | Onde rodou no CI |
|---|---|
| `test_testes_tocados` | parte 2 |
| `test_forge.Orcamento` | parte 5, com o módulo `test_forge` |
| `test_jarvis_nucleo` | parte 5 |
| `test_metricas_texto` | parte 6 |
| `test_orcamento_instrucao` | parte 6 |
| `test_forge_mutante.ConferirTodas` | parte 7, na unidade `test_forge_mutante` |
| testes afetados | são parte da suíte inteira; o run registrou o modo `inteira` |

- O check exigido `bateria` só passa com as partes, o teto de pulados, os passos, as verificações longas, a mutação e os pareceres em success; pulo ou cancelamento reprova. A regra da `develop` exige `bateria`, a bateria da segunda versão e `catraca`, lidas pela API.
- `scripts/suite-partes.py` documenta a divisão como fechada: todo teste descoberto cai numa parte, ou a parte reprova.

## O que não ficou mais fraco
- Sem diferença contra a base: `.github`, `.githooks`, `hooks`, `scripts`, `bin/forge-testes`, `tests/config.json`, `docs`, `agents` e `skills` (na primeira rodada; o que mudou depois está em "Revalidação").
- `prova_do_ci`, `conferir_provas` e a prova da entrega pelo CI estão fora do diff. O brief segue pedindo a descrição do PR, a entrega e os checks do head.
- Branch fora da forma segura continua sem ir ao comando: o brief fica com o marcador (`test_branch_fora_da_forma_fica_com_o_marcador`).
- O parâmetro `entregar`, agora sem efeito, não abre entrada nova: nada dele chega ao texto do brief.
- Os dois testes que saíram sem substituto conferiam só as linhas retiradas (a das referências dos afetados e a igualdade com a constante apagada). Os quatro mutantes que saíram miravam trechos que não existem mais. Os quatro novos barram a volta das provas dos afetados e de tamanho de texto, a perda da prova da descrição e a troca da frase do CI.
- Rodei os dois módulos de teste tocados: 47 testes, OK. Mutação: valem os cinco checks das specs do diff, verdes no head.

## Para a volta já aberta
Os pontos do QA e do review não se repetem aqui. A sobra na volta de item antigo pede prova a mais, não a menos: não é falha de segurança. No conserto dela, a revalidação vai conferir uma coisa: que o filtro da cópia do `## Pronto quando` tira só as três provas retiradas, pela forma exata delas, e mantém todas as outras linhas, inclusive um teste do próprio item escrito à mão.

## Riscos aceitos e ferramentas
- Riscos aceitos: nenhum.
- Leitura do código, do CI e da regra da `develop`; testes tocados. O detector de segredos não está nesta máquina; no diff lido não há segredo.
- O log completo das partes não abriu por destino de rede fora da lista; não o liberei e usei as anotações dos checks.

## Revalidação no head d4986c1c11ca11377f0570595ebee255623edcae
Delta lido: a85c0cb4b30018ed78eb8cd9233170b742190f6e até o head novo, dois commits, sete arquivos. **Continua aprovado, sem achado aberto e sem achado novo.**

### A1: fechado
O corpo do PR, em "O que afrouxa", agora diz que a conferência da entrega também deixa de repetir na máquina o tamanho de texto e os achados recorrentes.

### O filtro da volta tira só as três provas
`PROVAS_RETIRADAS` e `sem_as_provas_retiradas` (`bin/forge-check:6234` e `bin/forge-check:6251`), usados num lugar só, na cópia do `## Pronto quando` (`bin/forge-check:6410`).
- **Forma do gerador:** são nove formas das três provas. Achei a origem das nove no histórico do gerador.
- **Linha inteira:** a comparação é da linha completa, com o prefixo `(cmd, do autor)` e todo o texto que segue o comando. Mudou o texto, sobrou texto ou faltou texto, a linha fica.
- **Numeração:** o número seguinte sai do brief anterior inteiro, antes do filtro (`proximo`, em `gerar_volta`). Prova nova não reusa o número de uma retirada.

### Os dois curingas não escondem prova legítima
O nome do script aceita uma palavra, sem espaço nem crase; o formato das refs acaba na aspa. Para uma linha sumir, ela precisa trazer também o texto inteiro que o gerador escrevia. Sondas minhas, chamando só a função do filtro:

| Linha | Resultado |
|---|---|
| outro script, com texto próprio ou sem texto | fica |
| texto do gerador com um complemento no fim | fica |
| dois comandos separados por espaço no lugar do script | fica |
| outra base no comando | fica |
| formato das refs com crase, ou que fecha a aspa e segue com outro comando | fica |
| comando das refs com texto próprio | fica |
| mesma prova sem o `do autor` | fica |
| outro script, com o texto inteiro do gerador | sai |
| dois comandos colados por `;`, sem espaço, com o texto inteiro do gerador | sai |

As duas últimas são o limite do curinga. Não são caminho de ataque: exigem copiar palavra por palavra a frase do gerador numa prova que não é dele, o filtro não executa nada, e o CI segue exigido para juntar.

Nos briefs já guardados, só lidos (17572 arquivos), o filtro reconhece 2755 linhas, todas numa das nove formas; nenhuma pelo curinga do nome do script e uma pelo das refs. Outras 696 linhas de prova que citam os mesmos testes ou opções, com outro texto, ficam.

### Nada além do que o dono decidiu ficou mais fraco
- afrouxamento no delta: o mesmo já declarado acima, agora também no brief de volta. É a decisão de 31/12 10:44 aplicada à volta, sem item novo.
- Contra a base, seguem sem diferença `.github`, `.githooks`, `hooks`, `scripts`, `tests/config.json`, `docs` e `agents`. Em `bin/forge-testes` mudou só um comentário; nas duas páginas de `skills`, só a frase que diz o que o autor roda.
- As outras partes do brief de volta seguem copiadas como antes, e as provas da entrega e da cobertura de mutantes continuam acrescentadas.
- Entrada longa não trava o filtro: uma linha de 2 MB levou 0,02 s.
- Rodei os dois módulos de teste tocados no head novo: 50 testes, OK. Mutação: os cinco checks das specs do diff, verdes neste head, com os oito mutantes novos do filtro na spec do item.
- O CI do head terminou em success. Pendentes, só os que esperam parecer e rótulo.
- Não gerei nem selei brief com a ferramenta real.
