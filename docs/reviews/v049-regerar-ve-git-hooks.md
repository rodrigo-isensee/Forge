---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-regerar-ve-git-hooks
commit: 7409645ae384503351df8507bc27f327135d1c54
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049, E1.3446 (PR 1680), o `--regerar` vê os hooks e o config do git

## Achados
- A1 (recomendado) bin/forge-testes:1475 · A mensagem culpa sempre o gerador e manda desfazer. Se o caminho é do diretório comum do git e a escrita foi de outro processo, desfazer apaga trabalho alheio. Sugestão: nesse caso, dizer que pode ter sido outro processo e mandar conferir e rodar de novo.
- A2 (recomendado) tests/test_testes_tocados.py:2784 · Nenhum teste novo cobre a falha do git ao dizer o diretório comum. O código está certo (sonda: saída 2, sem rodar o gerador), mas a prova não ficou na suíte. Sugestão: um git falso que falha só nesse `rev-parse`.

## Parecer
Aprovado. Afrouxamento real: não. A mudança só acrescenta caminhos à comparação; a lista fechada, a fotografia do `git status` e os testes antigos seguem iguais.

- ci: 7409645ae384503351df8507bc27f327135d1c54 verde

Lido no `gh pr checks 1680`: as 10 partes da suíte, a instalação, as verificações longas e a mutação das duas specs do diff passaram; só `bateria (espera parecer)` está pendente, à espera deste parecer.

### Falso vermelho declarado pelo autor
Aceitável como está; não bloqueia.
- O erro cai para o lado seguro: saída 2, nunca 0 indevido, e nada é desfeito pela ferramenta. Rodar de novo resolve se a escrita não se repetir.
- A janela é a duração do gerador, e a comparação é por conteúdo e modo, não por data. Criar e apagar um ramo sem upstream durante o gerador saiu 0 na sonda; gravar uma seção `branch.*` no `config` saiu 2, como declarado.
- Ignorar `branch.*` abriria brecha para economizar um caso raro. No diretório comum de `/workspaces/Forge`, `config` e `hooks/` têm última modificação em 03/12.
- A mensagem basta para achar o caminho, mas não para entender a causa: o aviso sobre outro processo está só na ajuda. É o A1.

### Git falha ao dizer o diretório comum
`git()` levanta `RuntimeError` com código diferente de zero, dentro do `try` que antecede o gerador. Na sonda, com um git falso que falha só nesse `rev-parse`: saída 2, "regerar sem veredito" com o erro do git, e o derivado intocado. Falta o teste (A2).

### Gerador que só escreve a lista fechada
Segue saindo 0: conferido por sonda no repositório principal e, na worktree, pelo teste novo do diretório comum.

### O que mais foi conferido
- `tests.test_testes_tocados.Regerar`, à mão no head: 22 testes, OK.
- Link não é seguido, fifo não é lido e pasta ilegível vira "sem veredito"; cada um tem teste.
- Código de produção abaixo do teto de 150 linhas, um comportamento só, fragmento de changelog presente e ajuda atualizada.
- Fora do alcance, como o PR declara: `config.worktree`, `info/attributes` e arquivos incluídos pelo `config`.
