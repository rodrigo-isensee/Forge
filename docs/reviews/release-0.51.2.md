---
tipo: review
contrato: 1
pedido: release-0.51.2
branch: melhoria/release-0.51.2
commit: 3848fcd47ddd9d77d27cee323af2fcb2f5082186
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: leva da 0.51.2 contra a main (release-0.51.2 E2.1)

Lido o diff de `bin/`, `hooks/`, `skills/` e `templates/` de origin/main (fd636c0b441aa446a05435f8b190d91f3ffda7fa) até o `commit:`, a marca, o corpo do PR 1970 e os testes que a catraca aponta. `scripts/`, `agents/`, `stacks/`, `docs/regras/`, `.github/` e `tests/catraca.py` não mudaram. Cada PR já tem parecer próprio; aqui se julga o conjunto.

## Achados
- A1 (recomendado) bin/forge-copia:2198 · Em máquina que nunca fez a limpeza geral, o primeiro `forge-copia limpar` dentro do sandbox recusa, porque não cria a trava (#1952, ensaiado no review dele). Nada se perde, e a mensagem diz o que fazer. O "Para quem atualiza" não avisa; dizer isso no PR da main.

## Parecer
Aprovado. Nenhum bloqueante: não achei, no conjunto, nada que quebre quem atualiza ou perca dado.

### Como os PRs se juntam
- **`forge-copia limpar` (#1949, #1952):** o clone e a worktree saem pelo mesmo caminho (troca de nome, nova conferência, remoção), agora com a trava da limpeza geral em modo dividido. O `varrer` não chama o `limpar`, então a trava não se segura a si mesma. A conferência do origin vale antes e depois da troca de nome.
- **`forge-fechar --limpar` (#1941, #1954):** a conferência do reflog, do primeiro, roda duas vezes pelo caminho do segundo. Ele não pega a trava do #1952, mas usa os mesmos nomes que o `varrer` lê no `.lixo/` e acompanha a pasta pelo dispositivo e inode: se o `varrer` a devolver no meio, o aviso diz onde ela está. A faxina pula o `.lixo/`.
- **`base --desligar` (#1961) com o `.lixo/` (#1949, #1954):** a procura de dependentes desce no `.lixo/`, então a sobra de uma limpeza parada também segura a base. É a recusa segura; a entrada do CHANGELOG diz que a receita não serve a ela.
- **Brief de parecer (#1951, #1962):** o primeiro manda parar no commit, e o segundo troca a prova do remoto pela do commit local. Juntos fecham a contradição que os pareceres do #1951 apontaram.
- **`bin/forge-check` (#1928, #1951, #1962):** trechos separados. O #1928 muda a comparação de commits; os outros dois, só texto do brief.
- **`hooks/conformidade.py` (#1931, #1948):** trechos separados. Um acrescenta uma entrada às listas de proteção; o outro muda a leitura do `git config`.
- **Prazo do git (#1950) e plano de testes (#1963):** o `forge-mutante` e o `forge-testes` mudam em pontos separados, e a saída 2 continua reprovando.
- **Publicação e hook de parecer (#1920, #1923):** arquivos diferentes, sem estado em comum. O primeiro repete só a releitura no 404; o segundo só restringe o atalho.
- **Testes (#1947, #1958, #1959, #1960, #1965, #1966):** não tocam `bin/` nem `hooks/`.

### Marca e CHANGELOG
- Contra a develop em 345520248bb53fa838bcffed4fb0274e4a1cbe1a mudam só o `CHANGELOG.md`, as duas `plugin.json` e os 23 fragmentos apagados. Nenhuma linha de código.
- Comparado por script: 23 fragmentos, 23 entradas, 23 na seção 0.51.2. São 16 idênticas e 7 com texto acertado: #1931, #1949, #1954, #1960, #1961, #1962 e #1963. O resto do `CHANGELOG.md` é igual.
- Os sete acertos dizem o que o código faz e fecham o achado de texto que os motivou. As entradas de código foram lidas contra o diff; as de teste e de texto, pelos arquivos do diff e pelos pareceres de cada PR.

### Corpo do PR 1970
- Os 23 PRs do corpo são os 23 merges do git desde a main. Os oito com rótulo conferem com os do GitHub: #1920, #1923, #1928, #1931, #1948, #1950, #1951 e #1962.
- As 760 linhas do `teto:` conferem: 626 acrescentadas e 134 removidas em `bin/`, `hooks/`, `scripts/` e `tests/catraca.py`.

## Regras afrouxadas da versão
- afrouxamento real: não. Nenhum dos 23 PRs enfraquece recusa, trava, limite ou asserção que protegia alguma coisa; os 69 pareceres da leva dizem o mesmo, e a leitura do conjunto não achou soma de mudanças que afrouxe.

| PR | Arquivo protegido | O que muda | Afrouxa? | Rótulo |
|---|---|---|---|---|
| #1920 | `bin/forge_pareceres.py` | relê por até 30 s o comentário que dá 404; nada sai sem reler e comparar | não | sim |
| #1923 | `hooks/parecer.py` | o atalho do resultado gravado ganha exigências | não | sim |
| #1928 | `bin/forge-check` | compara pelo `git diff-tree`; intervalo e opção são recusados | não | sim |
| #1931 | `hooks/conformidade.py` | uma entrada a mais em cada lista de proteção | não | sim |
| #1948 | `hooks/conformidade.py` | lê o `git config` na ordem do git; opção desconhecida conta como gravação | não | sim |
| #1950 | `bin/forge-mutante` | o prazo estourado sai 2, e não 1; os dois reprovam | não | sim |
| #1951 | `bin/forge-check` | texto da linha de envio do brief | não | sim |
| #1962 | `bin/forge-check` | textos e provas que o brief gera | não | sim |

**Pontos que parecem afrouxar e não afrouxam**
- #1948: formas recusadas por engano passam a ser aceitas. O QA dele as passou ao git, e nenhuma gravou.
- #1962: a prova do parecer, só leitura, deixa de comparar o remoto; gravar a entrega ainda o exige.
- #1963: no corte local com vários arquivos, um módulo pode ceder a vaga a outro; o CI roda todos.

### O que a catraca acusa contra a main
`tests/catraca.py --modo regras --base origin/main`, rodada aqui; o arquivo é igual ao da main.
- **No `commit:`:** rc 1, nove violações, todas `R-CONFORMIDADE`, as que o corpo lista: cinco arquivos protegidos e quatro testes com valor esperado trocado, medidos contra o head aprovado do #1961 (1e9124a9a179).
- **Em ce9f77d631d99a698236fb1d96d28d064c36ed32**, que só acrescenta o parecer de devops aprovado sobre a marca: rc 1, cinco violações, só os arquivos protegidos. As quatro de teste saíram, como o corpo previa.
- O PR para a homolog e o da main continuam precisando do rótulo do dono pelos cinco arquivos. Nenhuma outra regra aparece.

### Os sete testes com valor esperado trocado
São os que a catraca aponta e os que o corpo lista. Lido o diff de cada um; a proteção segue exigida:
- #1928 (1), `test_sem_commit_so_com_todos_os_git_em_zero`: a falha simulada mira o comando novo, e a entrega continua tendo de reprovar.
- #1949 (1), `test_clone_com_worktree_ligada_fica`: exige o motivo inteiro, mais estrito.
- #1951 (1), `test_portao_manda_rebase_e_traz_o_id_do_pedido`: exige também o remoto e a branch no comando, mais estrito.
- #1962 (3), `test_5_...` e `test_6_...` de `test_pq_entrega_do_head.py`: a prova passa à forma `--pedido` no Forge, e a forma antiga segue exigida fora dele. `test_parecer_com_pr_so_aprova_com_o_ci_do_head_verde`: exige o commit que vale, e a frase que recusa check pendente ou vermelho não mudou.
- #1963 (1), `test_arquivo_mapeado_renomeado_inclui_os_modulos_do_caminho_antigo`: a lista ganhou dois módulos e não perdeu nenhum.

### Testes e CI
- ci: 3848fcd47ddd9d77d27cee323af2fcb2f5082186 verde
  Run 52567294702: suíte 10/10, instalação, mutação, passos e verificações longas em pass; catraca contra a develop em pass (run 52567294800). Só a `bateria` espera o parecer.
- Os 69 pareceres que a leva traz (review, QA e segurança dos 23 PRs) estão aprovados, sem achado bloqueante em aberto.
- Não verificado: suíte e mutação à mão (máquina carregada; valem as do CI), sondas à mão do conjunto (o "Como os PRs se juntam" vem da leitura), e `forge atualizar` e `forge voltar-versao` de ponta a ponta.
