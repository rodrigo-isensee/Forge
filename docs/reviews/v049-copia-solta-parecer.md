---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-parecer
commit: abcec2f22aaccb2550cd903562a942e8f48e0619
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049, o parecer já enviado não segura a cópia terminada (PR 1832, revalidação E1.4098)

## Achados
- A2 (recomendado) bin/forge-copia:1268 · a guarda nova só olha o lugar padrão das trocas; com o git de quem chama configurado para outro lugar, o caso do A1 ainda sai, e a base o segurava (reproduzido no limpar e no varrer). Segurar a cópia também nessa configuração, com teste

## Parecer
Aprovado, com um achado recomendado. Li só o delta desde `5ca0eb4afe7f95423455db76c2725984c5c63835` e, para a pergunta do alcance, o diff de `bin/forge-copia` contra a develop. Quem revisou não escreveu o código.

- ci: abcec2f22aaccb2550cd903562a942e8f48e0619 verde

**O A1 do parecer anterior fechou.** A cópia com qualquer entrada em `refs/replace` fica, no `limpar` e no `varrer`, com motivo próprio. O corpo do PR agora diz que o efeito da opção vai nos dois sentidos.

**Sonda repetida nas duas vias, em pasta descartável.** Três programas, com a árvore completa de cada um: a base, o head anterior e este.

| Caso | base | head anterior | este head |
|---|---|---|---|
| cópia limpa (controle) | sai | sai | sai |
| árvore trocada, índice do HEAD real (o A1) | fica | sai | fica |
| o mesmo, com a troca empacotada | fica | sai | fica |
| árvore trocada, índice da trocada, no `limpar` | sai | fica | fica |
| árvore trocada, índice da trocada, no `varrer` | fica | fica | fica |
| conteúdo de arquivo trocado | sai | sai | fica |
| commit trocado | fica | fica | fica |
| referência comum para objeto solto | sai | sai | sai |
| troca fora do lugar padrão (o A2) | fica | sai | sai |

Fora a linha do índice da trocada, o resultado foi o mesmo nas duas vias. A referência comum para objeto solto já saía na base: não é efeito deste PR.

**O PR inteiro, contra a develop, ainda solta algum caso fora da decisão do dono (26/12 12:53)? Sim, um: o do A2.** Ele exige uma troca manual gravada fora do lugar padrão e uma configuração própria no ambiente de quem chama a limpeza. Com a configuração comum do git, não achei nenhum. O rascunho igual a um arquivo enviado que não é parecer também sai, como o parecer anterior já dizia, sem perda de bytes.

**Por que o A2 não bloqueia.** É o critério usado no A1: os arquivos da cópia são iguais aos do commit enviado, e o que se perde é um objeto só local, depois de comando manual. O alcance é menor que o do A1. O peso dele para o rótulo é de quem o aplica.

**Leitura do delta.** 18 linhas em `bin/forge-copia`, 46 no PR inteiro, dentro do limite de 150. Todo erro de leitura segura a cópia, e a conferência entra na `sujeira()`, refeita antes de apagar. Custo aceito e escrito no corpo do PR: na worktree, uma troca no repositório principal segura todas as worktrees dele.

**Testes.** Os 18 de `HistoricoTrocado` e `ParecerPublicado` passaram na minha cópia. No CI deste commit passaram a suíte e a mutação das três specs. As guardas novas em `if` têm mutante declarado.

**Cópias reais, só com `--seco`.** Às 02:51 de 27/12, com este head: 31 sairiam e 77 ficam, de 108 entradas. Nenhuma ficou pelo motivo novo, e nada foi apagado.

**Afrouxamento.** O rótulo `afrouxa-regra` espera as três revisões neste head. Guardar e conferir a saída do `varrer --seco` novo segue como condição da instalação, não deste merge.
