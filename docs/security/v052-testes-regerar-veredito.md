---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-testes-regerar-veredito
commit: 5cfc9d157a8ec79fca9165dd6a62816c3733d794
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-01
---
# Review de segurança: v052, `--regerar` com o veredito e a causa certos (E900.1668)

Gatilhos: nenhum dos itens da R-SEGURANCA; parecer pedido pela etapa (classe do pedido).

Três rodadas neste arquivo. Vale a terceira, no fim: A1 a A5 fechados, nenhum achado novo.

# Primeira rodada, head d39b926f79e3b5d9e3aafed18f9c56471a962cfa (reprovado, CI verde)

O PR fecha o que se propôs nos casos comuns e não afrouxa nada. Reprova por quatro defeitos provados contra os critérios da etapa: três saem 0 quando deviam sair sem veredito, e um é regressão. Severidade baixa nos quatro: só quem já roda código na cópia do autor os alcança, e o CI confere de novo. A correção é uma só, pequena, num arquivo.

## Achados da primeira rodada
- A1 (bloqueante) bin/forge-testes:1851 · o `glob` cala a falta de permissão: com `worktrees/`, ou a pasta de uma worktree, sem permissão de entrar, a fotografia a toma por vazia e o `--regerar` sai 0. Critério: erro de permissão nunca aprova
- A2 (bloqueante) bin/forge-testes:1842 · regressão: o `ls-files -v` lê todo nome versionado e o `git()` só aceita UTF-8; um arquivo versionado com byte fora dele, limpo, derruba o `--regerar` com traceback e saída 1 (gerador vermelho); na develop saía 0
- A3 (bloqueante) bin/forge-testes:1843 · o `is_file()` responde falso quando falta permissão na pasta: o arquivo escondido pelo índice vale `None` antes e depois, a escrita nele some e sai 0
- A4 (bloqueante) bin/forge-testes:1881 · `except Exception` não pega `SystemExit`: o gerador que chama `sys.exit(0)` ao carregar encerra o `--regerar` com saída 0, sem linha nenhuma; devia ser sem veredito, saída 2

## Sondas da primeira rodada
- S1 · A1: `.git/worktrees/w` em modo 000; o gerador grava `config.worktree` nela e devolve o modo; `--regerar --base develop` · espera: rc=2, sem veredito · obtido: rc=0, `regerar rc=0`
- S2 · A1: `.git/worktrees` em modo 000, gerador sem escrita a mais · espera: rc=2, sem veredito · obtido: rc=0, `regerar rc=0`
- S3 · A2: `docs/\xff\xfe.txt` versionado e limpo; gerador sem escrita a mais · espera: rc=0, como na develop · obtido: rc=1, traceback de UnicodeDecodeError em `git()`
- S4 · A3: `tests/config.json` em `skip-worktree`, `tests/` em modo 000; o gerador o altera e devolve o modo · espera: rc=2 · obtido: rc=0, `regerar rc=0`
- S5 · A4: gerador único da cópia com `import sys` e `sys.exit(0)` no corpo do módulo · espera: rc=2, sem veredito, com a causa · obtido: rc=0, stdout e stderr vazios

## Detalhe da primeira rodada
Dono dos quatro: `tech-lead`. Esforço: P.

Correção mínima, conferida numa cópia descartável (as cinco sondas dão o esperado, e os demais casos abaixo não mudam):
- **A1:** trocar o `glob` por `os.scandir(comum / "worktrees")`, com só `FileNotFoundError` valendo lista vazia, e entregar `<pasta>/config.worktree` de cada pasta ao `lstat` que já existe, que levanta a falta de permissão.
- **A2:** `os.fsdecode(saida)` no lugar de `saida.decode()` em `git()` (linha 465): o byte solto fica no nome, o arquivo é lido e o `visivel` o escapa. Cobre também o nome assim criado pelo gerador ou novo na árvore, que já quebrava na develop. Confira os outros usos do `git()` que imprimem nome.
- **A3:** `os.stat` com só `FileNotFoundError` e `NotADirectoryError` valendo `None`; ler quando for arquivo regular. Visto no interpretador local, a mais nova das versões do CI.
- **A4:** `except (Exception, SystemExit)`.

Cada um pede teste e mutante. O teste de permissão simula a recusa, como o `test_hooks_sem_permissao_de_entrar_nao_passa_por_vazia`, porque o root a ignora.

Critérios da etapa:
- **Nome malformado:** quebra de linha, ESC, controle de 8 bits, inversor de direção, separador de linha, `$(...)`, crase, `%s{0}` e byte solto em `hooks/` saem escapados ou literais, com saída 2. Nenhum vira comando: o nome só é impresso. Falha o A2.
- **Falha fechada:** `hooks/` em 000 e em 644, arquivo escondido ilegível, gerador com erro de sintaxe, sem lista ou com byte nulo saem 2. Falham A1, A3 e A4.
- **Afrouxamento real: não.** Toda escrita recusada pela develop nas sondas segue sem aprovação no head. Passam a ser recusadas as que a develop aceitava: as duas marcas do índice, `config.worktree`, `hooks` por link (direto, em cadeia ou pendente) e `hooks/` em 644. Nenhum teste deixa de rodar; a asserção trocada em `test_link_nos_hooks_do_git_nao_e_seguido` aperta.

# Segunda rodada, head 2b9b7e690f33e8d43df50d8e1b30207391ab1d43 (reprovado)

Delta lido: `git diff d39b926f7 2b9b7e690`, os dois commits da E900.1676. O conserto fecha os quatro achados, mas reusa o nome de uma constante que já existia no arquivo e quebra o `--afetados`. O CI do head está vermelho por isso: falharam as partes 1, 2, 4, 5 e 10 da suíte.

## Achados da segunda rodada
- A5 (bloqueante) bin/forge-testes:1825 · regressão: `SEM_ARQUIVO` já era o texto da linha 1049; redefinido como tupla de erros, o `startswith` da linha 1060 levanta TypeError e o `--afetados` sem teste a rodar sai 1 com traceback; a nota da linha 1041 imprime `(2, 20, 40)`. Na develop, saída 0

## Sondas da segunda rodada
- S6 · A5: brinquedo com `tests/test_a.py` e um `novo.txt` que nenhum teste lê; `forge-testes --afetados --base develop` · espera: rc=0, `nada a rodar`, como na develop · obtido: rc=1, TypeError: tuple for startswith must only contain str, not int

## Detalhe da segunda rodada
**A5.** Dono: `tech-lead`. Esforço: P. Severidade informativa em segurança: falha fechada, sem caminho de ataque. Bloqueia por defeito provado e CI vermelho. No envio com os testes afetados ligados, o plano que falha faz rodar a suíte inteira local, em vez de nada.
- Correção mínima: outro nome para a tupla nas linhas 1825 e 1842 (conferi com `ERROS_DE_AUSENCIA`); a linha 1049 fica como está. Acompanham o nome o mutante da guarda `SEM_ARQUIVO = (errno.ENOENT, ` em `tests/mutantes/v049-regerar-ve-git-hooks.json`, os da guarda `if erro.errno not in SEM_ARQUIVO:` em `tests/mutantes/v052-testes-regerar-veredito.json` e `tests/mutantes/v052-testes-regerar-veredito-2.json`, e o motivo da isenta no penúltimo.
- Prova numa cópia descartável com a troca: os testes que as anotações do CI apontam e a classe `Regerar` passam, 81 verdes; a S6 sai 0; as sondas de permissão seguem em 2.
- Teste novo não é preciso: os que já existem pegam o defeito. É o único nome definido duas vezes no nível do módulo.

**A1 a A4, fechados**, com S1 a S5 repetidas no head novo e a família varrida contra a develop:
- **A1 fechado** (`bin/forge-testes:1865`, `:1837`): `worktrees/` em 000, 644 e 311, a pasta de uma worktree em 000, as duas por link para pasta fechada, `config.worktree` ilegível e a pasta fechada pelo próprio gerador saem 2, com a causa.
- **A2 fechado** (`:466`, `:2244`): o nome fora de UTF-8 versionado e limpo sai 0, também em outras duas localidades; criado pelo gerador, em `docs/`, `hooks/` ou `worktrees/`, sai 2 com o byte escapado. Nos outros usos do `git()`, lidos no código, o módulo de teste da base fora de UTF-8 segue tratado como ilegível.
- **A3 fechado** (`:1855`): o escondido ilegível, ou em pasta fechada, sai 2; link em círculo parado sai 0, e trocado por conteúdo sai 2; arquivo escondido trocado por fila nomeada sai 2.
- **A4 fechado** (`:1897`): `sys.exit` com 0, vazio ou com texto, e chamado ao percorrer a lista, sai 2 com a causa. Interrupção e exceção fora da hierarquia comum seguem com saída diferente de 0.

Critérios da etapa:
- **Erro de leitura que aprova:** nenhum nas leituras que o PR acrescenta. O que a develop também aceita e só alcança quem já roda código na cópia não é defeito do delta e foi relatado à parte, para cartão.
- **Afrouxamento real: não.** Toda sonda recusada na develop segue recusada no head. Passam a ser recusadas também pôr, tirar e trocar a marca do índice. O `worktrees` que é um arquivo passa de 0 a 2, para o lado fechado. Os mutantes alterados só acompanham o texto novo das guardas, e os checks de mutação das quatro specs do diff estão verdes no head.

# Terceira rodada, head 5cfc9d157a8ec79fca9165dd6a62816c3733d794 (aprovado)

- ci: 5cfc9d157a8ec79fca9165dd6a62816c3733d794 verde

Delta lido: `git diff 2b9b7e690 5cfc9d157`, um commit (E900.1679), quatro arquivos, sete linhas trocadas. É só a troca de nome da tupla; nenhuma lógica muda.

- **A5 fechado** (`bin/forge-testes:1825`, `:1842`): a tupla se chama `ERROS_DE_AUSENCIA`, e o `SEM_ARQUIVO` da linha 1049 volta a ser o texto que as linhas 1041 e 1060 usam. Nenhum uso do nome antigo sobrou com o sentido da tupla, e nenhuma constante, função ou classe do módulo é definida duas vezes. A S6 repetida sai 0 com `nada a rodar`, igual à develop.
- **A1 a A4 seguem fechados:** S1 a S5 repetidas no head dão o esperado (2, 2, 0, 2 e 2), e a varredura da família, 70 casos contra a develop, não mostra defeito novo.
- **Conserto sem defeito novo:** os três arquivos de mutantes só acompanham o nome. Os checks de mutação das quatro specs do diff estão verdes no head.
- **Afrouxamento real: não.** A lista de erros tem os mesmos três valores, a falta de permissão segue sem passar por ausência, e toda sonda recusada na develop segue recusada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sondas em repositórios de brinquedo, a ferramenta da develop (d7b2e862f5698fb6b7fa0850ccb8ff1dca961b29) contra a do head; as de permissão, sem o privilégio do root que a ignora. Testes do diff na terceira rodada: a classe `Regerar` e o módulo `tests.test_testes_diz_a_causa`, 56 verdes no head. Suíte e mutação: pelo CI do head. O `gitleaks` não está no PATH: o diff foi lido à mão, sem segredo.
