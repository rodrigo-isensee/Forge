---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-limpar-indice-cego
commit: c07ae05c9865e842a7fb378a2203020b434dc5a5
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-limpar-indice-cego (E900.132, PR 1749)

## Parecer
Aprovado, sem achados. Afrouxamento real: não. A mudança só acrescenta dois motivos para a cópia ficar, no fim da `sujeira`; nenhuma conferência que já existia saiu ou mudou de ordem.

1. **Lugar e ordem.** Certos. A `sujeira` é o ponto comum do `limpar` e do `varrer`, roda no `avaliar` e de novo logo antes de apagar, e a leitura vale nas duas vezes. Lida depois do `status`, a marca posta entre os dois ainda segura a cópia. A ordem não é linha de guarda, e o teste dela basta: com a leitura movida para antes do `status` numa cópia de rascunho, `test_marca_posta_depois_do_ultimo_status_fica` falhou, com a cópia apagada.
2. **Custo.** Aceitável: num repositório de brinquedo com 50.002 arquivos, a leitura levou de 0,01 a 0,06 s, e o `status` que já rodava, cerca de 0,1 s.
3. **Mutantes.** Os cinco da spec caem pela guarda que declaram. Rodados um a um na cópia de rascunho, a falha foi a esperada: cópia apagada no da marca minúscula, no da marca `S`, no do `ls-files` que falha e no do motivo devolvido; cópia recusada à toa no do nome com quebra de linha. Tirar o `-z` ou o `-v` do comando também derruba os testes. O check de mutação do CI está verde no head.
4. **Mensagem.** Ensina certo. Em brinquedo, os dois `update-index` e o `sparse-checkout disable` tiraram a marca, preservaram o conteúdo editado, e o `git status` passou a mostrar a mudança. Com as duas marcas no mesmo arquivo são precisos os dois comandos, e a recusa cita ambos.
5. **Corpo do PR e fragmento.** Dizem o que o código faz, inclusive o custo aceito (sparse-checkout e marca sem mudança passam a ficar), e não trazem caminho de ataque. Contra o `bin/forge-copia` da base, 10 dos 11 testes novos falham; o que passa é o do nome com quebra de linha, que guarda contra a recusa à toa.

Tamanho: 11 linhas novas de código, um comportamento só.

- ci: c07ae05c9865e842a7fb378a2203020b434dc5a5 verde
