---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-aviso-de-submodulo
commit: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 (E900.354, PR 1787)

Gatilhos: controle do Forge (`bin/forge-atualizar`, saída mostrada no terminal)

## Escopo lido
Diff `a26993d0..4fd333bb`: `bin/forge-atualizar:521-523`, `tests/test_atualizar_aviso_de_submodulo.py`, `tests/mutantes/v052-atualizar-aviso-de-submodulo.json` e o fragmento do changelog. Lidos também, sem mudança no diff: `bin/forge-upgrade:55-63` e `167-168` (quem monta a linha) e `bin/forge-atualizar:229-234` (quem a captura).

## Respostas do brief
- **Caractere de controle no nome do submódulo:** não chega ao terminal por esta linha. O nome passa por `visivel` (`bin/forge-upgrade:61,168`) antes de ser impresso, e a linha repassada já vem tratada. Conferido em projeto de brinquedo, do `forge-upgrade` até a tela: cada caractere de controle ou invisível saiu como `?`, o aviso ficou numa linha só e a saída inteira não trouxe nenhum caractere de controle além da quebra de linha.
- **Outra parte da saída do `forge-upgrade`:** não passa. O filtro exige o começo fixo do aviso (`bin/forge-atualizar:522`), e a saída das migrações leva o prefixo `  | ` (`bin/forge-upgrade:176`), que não casa com ele. Provado por `assertSoOAviso` e `test_sem_submodulo_nao_mostra_aviso`, com a guarda do filtro na spec de mutantes do diff.
- **O que decide o sucesso:** não muda. As linhas novas só imprimem, depois da conferência do código de saída do `forge-upgrade`; não alteram `codigo`, `saida`, o ramo, a integração da develop nem a avaliação do doutor. O aviso sai também quando o doutor acha problema novo, e o código de saída segue 1 (`test_problema_novo_do_doutor_mostra_o_aviso_e_o_achado`).
- **Execução:** o texto repassado só é impresso; nada dele vira comando.

afrouxamento real: não. Em relação à develop, nenhuma conferência, bloqueio ou regra foi retirada; só há um aviso a mais na tela.

## Verificações
- ci: 4fd333bb60efcf7d3d8ef6ad51ac841d3774fad2 verde (suíte 1/10 a 10/10, instalação, mutação das specs do diff, verificações longas, teto de pulados e catraca; pendente só a `bateria`, que espera os pareceres).
- Módulo novo `tests.test_atualizar_aviso_de_submodulo`, rodado localmente: 3 testes, OK.

## Riscos aceitos e ferramentas
Nenhum achado e nenhum risco aceito. Ferramentas: leitura do diff, o módulo novo de testes e uma conferência local em projeto de brinquedo. Sem varredura de segredos no PATH (lacuna; o diff não traz credencial nem configuração).
