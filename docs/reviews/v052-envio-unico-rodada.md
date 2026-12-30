---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: ad843b17c0460349a3cf1cf15af5cf956c87bb06
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, envio único dos pareceres por rodada (E900.1326, PR 2032, revalidação da volta 1)

## Parecer
**Aprovado.** A junção deixa de cobrar o parecer herdado que segue valendo, sem mudar o critério do merge. Os dois achados de redação da rodada anterior (A1 e A2) foram corrigidos, e não há achado novo.

afrouxamento real: não. A única recusa que saiu é a do parecer herdado ainda válido, e o `forge-check pr` confere tudo de novo antes do merge. Risco: um `revalida: não` errado deixaria o envio sair sem esse parecer, mas não o merge.

- ci: ad843b17c0460349a3cf1cf15af5cf956c87bb06 verde

As 10 partes da suíte, a bateria no Python 3.14, a instalação e a mutação das três specs do diff passaram. Os checks pendentes esperam os pareceres e o rótulo.

### Delta lido
`77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4..ad843b17c0460349a3cf1cf15af5cf956c87bb06`, pelo `forge-check parecer delta`. São um commit do autor e um merge da develop, que entrou sem resolução manual de conflito. O trecho da leitura neutra do git em `bin/forge-check` veio da develop.

### O herdado na junção
- Só sai da lista do que falta o parecer que cumpre três condições: o documento no head da branch tem o sha256 do texto publicado, não há mudança local nele, e o `parecer delta` termina em `revalida: não`.
- A resposta do delta vem de `veredito_do_parecer`, a mesma função do `forge-check pr`. O reprovado e o aprovado de domínio mudado dão `revalida: sim` e seguem faltando.
- Falha do delta sai antes da linha `revalida:`, e o parecer segue faltando. Publicação ilegível ou superada também não conta.
- Publicação nova no head, com o commit fora das cópias passadas, segue recusada: o texto dela não é o que está na branch.
- O critério do merge no `forge-check pr` não mudou: o commit do autor em `bin/forge-check` toca só `recusa_do_publicar` e o texto do brief.

### A recusa do `parecer publicar`
A condição de recusa é a mesma. O arquivo fora da forma passa a ser lido para a mensagem dizer o caminho certo; o de fora da raiz continua sem leitura. A troca de bytes inválidos na leitura não abre brecha: a autoria compara o sha256 do texto gravado pelo papel.

### Mutantes reancorados
- `tests/mutantes/v0481-g2-1-publicar-4.json`, arquivo ausente: segue tirando só o `is_file()`, com o mesmo teste.
- `tests/mutantes/v0481-g2-1-publicar-5.json`, arquivo sem frontmatter: muda só a âncora; a troca é a mesma, com o mesmo teste.
- Os dois morrem no CI. As condições novas têm mutante próprio em `tests/mutantes/v052-envio-unico-rodada.json`.

### Textos
As duas skills e o brief concordam: a volta abre com os pareceres exigidos, o CI vermelho anterior volta na hora, quem fecha a rodada envia, e na revalidação só entram as cópias da rodada.

### O que rodei
`tests.test_pareceres_envio_unico`, `tests.test_brief_envio_do_parecer` e cinco testes da recusa em `tests.test_forge_pareceres`: 50 testes, OK. A suíte inteira e a mutação são as do CI.
