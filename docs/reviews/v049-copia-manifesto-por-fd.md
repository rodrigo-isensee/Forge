---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-manifesto-por-fd
commit: 73680e8e49fded8ed1794de2567a7ccdc4cbb79d
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3182, PR 1632, P2a da cópia leve)

## Parecer
Aprovado. O diff (base e21105d0, head 73680e8e) faz o que o P2a do desenho pede (P2.5), nem mais nem menos:
- `bin/forge-copia:337-343` `abrir_regular` abre com `O_RDONLY|O_NOFOLLOW|O_NONBLOCK`, faz `fstat` e exige `S_ISREG`; fecha o fd antes de subir `OSError`. `conteudo` e `resumo` passam a usá-la; o `O_NONBLOCK` não muda a leitura de arquivo comum.
- `bin/forge-copia:405-437` `manifesto` percorre a árvore por fd, com uma pilha de `[fd, caminho relativo, nomes]` (sem recursão, um fd por nível), cada pasta aberta com `SEM_LINK` pelo fd da de cima, `os.stat(..., follow_symlinks=False)`, `readlink` e `resumo` por `dir_fd`. O `finally` fecha todos os fds, inclusive o que entrou na pilha antes de um `listdir` que falhou. A lista de saída é igual à do `os.walk` (o caminho relativo vem do `os.path.join("", nome)`, e a lista é ordenada no fim).
- A mudança de comportamento está declarada: a raiz que é link (ou que não abre) sobe `OSError`. O único chamador, `pelo_novo` (`:459`), está dentro do `try/except OSError` e converte isso em recusa. Antes, a raiz que não abria dava `[]` e a recusa vinha pela âncora que não batia. O resultado é o mesmo: instala a própria.
- Tamanho: 51 linhas em `bin/forge-copia` (H1, abaixo de 150), um comportamento só. Commit em Conventional Commits, fragmento em `changelog.d/`, critério de reversão no PR (é o mesmo do desenho, `desenho-copia-leve-2112.md:142`).
- Regras "leitura" do `praticas.md` que alcançam o diff (nomes, tamanho, duplicação, regras com ID): sem achado. A inicialização com `iter(())` antes do `listdir` é proposital: põe o fd na pilha antes de uma falha do `listdir`, para que o `finally` o feche.
- Testes: a classe `ManifestoPorFd` cobre a mesma lista do `os.walk` (com mínimo de 8 itens afirmado, incluindo o arquivo de 1 MiB+3), a FIFO direta e a FIFO trocada depois do `lstat` (num subprocesso com `-I`, ambiente limpo e teto de 10 s), a raiz link e a subpasta trocada por link. Os 7 mutantes declarados cobrem as guardas mudadas (`if`, `raise`, os dois flags do `open`, `SEM_LINK`, `if nome is None`, `while pilha`).
- Rodado por mim: `python3 -m unittest tests.test_forge_copia_deps` com `Ran 29 tests ... OK`. Fiz também uma sonda à mão na guarda `contextlib.suppress(OSError)` da descida (`:428`), que não tem mutante declarado: troquei por `if True:` e a suíte do item caiu (`FAILED (errors=1)`). A guarda está coberta. Não vira achado, porque a catraca não a conta como guarda.
- Segurança: o parecer é do `security-engineer` (`R-SEGURANCA`) e não o refaço aqui.

CI do head (PARECER-LE-O-CI): run 50791627218 no sha 73680e8e, com suíte 10/10, instalação, mutação das specs do diff, catraca (conferência) e verificações longas verdes; só `bateria (espera parecer)` está pendente.

- ci: 73680e8e49fded8ed1794de2567a7ccdc4cbb79d verde
