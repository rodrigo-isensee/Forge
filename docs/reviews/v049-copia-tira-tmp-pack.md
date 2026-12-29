---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-tira-tmp-pack
commit: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-27
---
# Review: v049 (E1.4113, PR 1834, etapa E1.3999)

## Achados
- A1 (recomendado) bin/forge-copia:2149 · a base de objetos ficou de fora, embora o desenho a inclua; a trava dela é outra. Incluir na etapa seguinte deste arquivo, com teste e mutante próprios, não neste PR.
- A2 (recomendado) tests/mutantes/v049-copia-tira-tmp-pack-2.json:1 · 13 mutantes em cada uma das duas specs, acima dos 8 por arquivo da prática do time; a ferramenta aceita até 16 e o CI rodou as duas. Dividir quando as specs forem tocadas de novo.
- A3 (recomendado) bin/forge-copia:2159 · visto na leitura: com a fila recusada, a mensagem termina em "nada apagado", mas a limpeza da linha 2149 já rodou e pode ter tirado uma sobra. Ajustar o texto; o código de saída está certo.

## Parecer
Aprovado. O diff faz o que a etapa pede, num comportamento só: 78 linhas de código, só adições.

- **Só sai a sobra velha do git?** Sim. O arquivo precisa passar em tudo: nome inteiro, arquivo comum, um link só, mais de 24 h, ninguém com ele aberto e identidade igual logo antes de apagar. Na dúvida, fica e avisa.
- **Alguma cópia muda de destino?** Não. A etapa não devolve nada à varredura, e a conferência de uso recente não lê a pasta de packs. Conferido em pasta descartável, com uma cópia que sairia: mesma linha e mesmo código de saída com e sem a sobra, no `--seco` e no `--apagar`.
- **Com outra limpeza em curso:** recusa com saída 2 e a sobra fica.
- **Guardas do desenho:** as cinco estão no código, com teste de comportamento e mutante declarado.
- **Testes:** os 20 do módulo novo passaram aqui. A suíte e a mutação são as do CI.
- **Limites:** os que a descrição do PR declara (processo que o sistema não mostra e o instante entre conferir e apagar) são aceitáveis para uma sobra que nenhum commit usa.

Pendência antes do merge, já declarada no PR: a medida, fora do sandbox, de quantos processos negam a leitura. Ela decide o ganho, não a segurança da mudança.

- ci: d58c0d88dc86777c9f9dbc4b74f29af9692e11e3 verde
