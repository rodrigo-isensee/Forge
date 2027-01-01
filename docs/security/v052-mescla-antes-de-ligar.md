---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mescla-antes-de-ligar
commit: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, consertos da junção automática (PR 2042, E900.1432)

Aprovado, sem achado. Os três recomendados A5, A6 e A7 de `docs/security/v052-mescla-automatica.md` estão fechados, com as sondas refeitas. A ferramenta segue desligada e nada a chama.

- ci: 4a97e01e2a58d7266d3089aba3d5198c3b4ccb00 verde
- afrouxamento real: não. O diff só acrescenta paradas, ou as antecipa, e tira uma dispensa da trava global.

## Gatilhos
Gatilhos: controles do Forge

## Sondas
- S1 · registro como link (pendente e para arquivo), pasta e fila nomeada · espera: para no início, sem mudança · obtido: código 1 nos quatro, nenhum PR aberto nem junção
- S2 · registro só de leitura e pasta sem escrita, sem o privilégio que ignora a permissão · espera: para no início, sem mudança · obtido: código 1 nos dois, nenhum PR aberto nem junção
- S3 · botão desligado, sem PR aberto e com PR aberto mais a opção de repetição · espera: para antes de abrir o PR · obtido: código 1 nos dois, nenhum PR aberto nem junção
- S4 · repetição dada à mão com a trava em uso por outro processo · espera: para no passo 3c · obtido: código 1, sem junção
- S5 · trava em uso e descritor 9 forjado: aberto na trava para escrita e para leitura, em outro arquivo já travado, e fechado · espera: para no passo 3c · obtido: código 1 nos quatro com a repetição e no de escrita sem ela, sem junção
- S6 · legítimos: botão ligado, e repetição com a trava livre · espera: junta no servidor falso · obtido: código 3 (limpeza pendente) e uma junção em cada

## Detalhe dos achados
As sondas usaram HOME de teste, repositório local e `gh` falso; nenhuma junção de verdade, e o arquivo do botão não existe na máquina, antes nem depois.

- **A5 fechado:** `bin/forge-fechar:465` prova o registro abrindo-o para acrescentar, no início (`bin/forge-fechar:468`) e de novo logo antes da junção (`bin/forge-fechar:3209`). Testes em `tests/test_mescla_antes_de_ligar.py`.
- **A6 fechado:** `bin/forge-fechar:468` lê o botão antes de abrir PR. O ensaio (`--dry-run`) segue sem o botão, porque não muda nada; o laço mantém a saída própria dele, com o botão lido antes de tudo, e cada item que ele chama passa pela conferência do início.
- **A7 fechado:** `bin/forge-fechar:3286` pede a trava em toda execução. O descritor herdado só serve se é o arquivo da trava, e mesmo assim a trava é pedida nele: quem não a tem não passa.

**Paradas da develop:** nenhuma some nem passa a valer mais tarde. O botão segue lido no passo 3c e no passo 6; a leitura do início é a mais. No teste antigo só mudou o passo esperado na mensagem, e a leitura do 3c ganhou teste próprio.

**Quem chama:** nenhum hook, workflow, agente, skill ou script usa a opção; só o próprio laço dela, que também para com o botão desligado.

**O que resta do registro:** o disco que enche entre a última conferência e a escrita ainda deixa a junção sem a linha, com aviso na saída. Aceitável, sem achado: não dá permissão nova nem pula conferência; a janela é a da própria junção; e o servidor guarda o PR, o head e o commit de merge, de onde a linha se refaz.

**Condições para ligar:** RB10 e RB11 seguem abertas e fora deste diff; este parecer não autoriza ligar.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Testes rodados à mão: os dois módulos que o diff toca, 35 testes verdes. A mutação das duas specs do diff está verde no CI. O registro como soquete não foi executado (o ambiente não deixa criá-lo); pela leitura, `bin/forge-fechar:465` só aceita arquivo comum. Nenhum workflow mudou.
