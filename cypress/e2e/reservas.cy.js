//Entrar a la pantalla de reservas con el usuario de pruebas
function ingresar() {
    cy.visit('/reservas/');
    cy.env(['USUARIO', 'CLAVE']).then(({ USUARIO, CLAVE }) => {
        cy.get('#usuario').type(USUARIO);
        cy.get('#clave').type(CLAVE, { log:false});
    });
    cy.get('#ingresar').click();
    cy.get('#panel').should('be.visible');
}

describe('Reservas', () => {
  beforeEach(ingresar);

  it('reserva cupos, calcula el total y cancela', () => {
    // elige el evento por su nombre (el texto del selector incluye fecha y cupos)
    cy.contains('#evento option', 'Taller de tejido').then(opcion => {
      cy.get('#evento').select(opcion.val());
    });
    cy.get('#cantidad').clear().type('2');
    cy.get('#total').should('contain', 'Total');

    cy.get('#guardar').click();
    cy.get('#mensaje').should('contain', 'La reserva fue confirmada.');
    cy.get('#lista').should('contain', 'Taller de tejido');

    // cancelar: Cypress acepta solo el confirm() del navegador
    cy.contains('#lista tr', 'Taller de tejido').contains('button', 'Cancelar').click();
    cy.get('#mensaje').should('contain', 'Reserva cancelada');
  });

  it('rechaza más de 10 cupos', () => {
    cy.contains('#evento option', 'Feria de sabores').then(opcion => {
      cy.get('#evento').select(opcion.val());
    });
    cy.get('#cantidad').clear().type('11');
    cy.get('#guardar').click();
    // el navegador o el servidor rechazan la cantidad y no se crea la reserva
    cy.get('#lista').should('not.contain', 'Feria de sabores');
  });
});